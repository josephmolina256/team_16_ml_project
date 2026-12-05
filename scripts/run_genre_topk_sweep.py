"""Run the complete genre-classification notebook for each configured K."""

import argparse
import gc
import json
import os
import re
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

import nbformat
import pandas as pd
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "spotify_genre_classification_deprecated.ipynb"
RESULTS_DIR = ROOT / "results" / "genre_topk_sweep"
K_VALUES = (5, 10, 25, 50, 112)
NOTEBOOK_TIMEOUT_SECONDS = 48 * 60 * 60


def write_progress(progress):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / "progress.json"
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")
    os.replace(temporary_path, path)


def tables_from_cell(cell):
    tables = []
    for output in cell.get("outputs", []):
        html = output.get("data", {}).get("text/html")
        if html:
            tables.extend(pd.read_html(StringIO("".join(html))))
    return tables


def cell_by_id(notebook, cell_id):
    matches = [cell for cell in notebook.cells if cell.get("id") == cell_id]
    if len(matches) != 1:
        raise ValueError(f"Expected one notebook cell with id {cell_id!r}, found {len(matches)}.")
    return matches[0]


def stream_text_from_cell(cell):
    return "\n".join(
        "".join(output.get("text", []))
        for output in cell.get("outputs", [])
        if output.output_type == "stream"
    )


def notebook_for_k(k):
    notebook = nbformat.read(NOTEBOOK_PATH, as_version=4)
    config_cell = cell_by_id(notebook, "db5f0b66")
    source, replacements = re.subn(
        r"(?m)^TOP_K\s*=\s*\d+\s*$",
        f"TOP_K = {k}",
        config_cell.source,
    )
    if replacements != 1:
        raise ValueError("Expected exactly one TOP_K setting in the notebook configuration.")
    config_cell.source = source
    return notebook


def execute_k(k):
    notebook = notebook_for_k(k)
    started_at = datetime.now(timezone.utc).isoformat()
    last_completed_cell = None
    write_progress({
        "status": "running",
        "current_k": k,
        "started_at": started_at,
        "last_completed_cell": None,
    })

    def checkpoint_cell(cell, cell_index):
        nonlocal last_completed_cell
        source_lines = cell.source.strip().splitlines()
        cell_title = source_lines[0][:160] if source_lines else "<empty>"
        failed = any(output.output_type == "error" for output in cell.get("outputs", []))
        if failed:
            write_progress({
                "status": "failed_cell",
                "current_k": k,
                "started_at": started_at,
                "last_completed_cell": last_completed_cell,
                "failed_cell": cell_index,
                "failed_cell_title": cell_title,
            })
        else:
            last_completed_cell = cell_index
            write_progress({
                "status": "running",
                "current_k": k,
                "started_at": started_at,
                "last_completed_cell": last_completed_cell,
                "last_completed_cell_title": cell_title,
            })
        checkpoint_path = RESULTS_DIR / "in_progress.ipynb"
        temporary_path = RESULTS_DIR / "in_progress.tmp.ipynb"
        nbformat.write(notebook, temporary_path)
        os.replace(temporary_path, checkpoint_path)

    try:
        NotebookClient(
            notebook,
            timeout=NOTEBOOK_TIMEOUT_SECONDS,
            kernel_name="python3",
            on_cell_complete=checkpoint_cell,
            resources={"metadata": {"path": str(ROOT)}},
        ).execute()
    except Exception as error:
        progress_path = RESULTS_DIR / "progress.json"
        progress = json.loads(progress_path.read_text(encoding="utf-8")) if progress_path.exists() else {}
        progress.update({
            "status": "failed",
            "current_k": k,
            "error_type": type(error).__name__,
            "error_message": str(error)[:1000],
        })
        write_progress(progress)
        raise

    cv_tables = tables_from_cell(cell_by_id(notebook, "fa637f93"))
    tuning_tables = tables_from_cell(cell_by_id(notebook, "bf9e5a76"))
    test_tables = tables_from_cell(cell_by_id(notebook, "cd706ab8"))
    artist_tables = tables_from_cell(cell_by_id(notebook, "124b2f92"))
    if not cv_tables or not tuning_tables or not test_tables or not artist_tables:
        raise RuntimeError(f"K={k}: expected result tables were not produced.")

    cv = cv_tables[0]
    tuning = tuning_tables[-1]
    test = test_tables[0]
    artist = artist_tables[0]
    for frame in (cv, tuning, test, artist):
        frame.insert(0, "k", k)

    metadata_text = stream_text_from_cell(cell_by_id(notebook, "f08a71c4"))
    selected_match = re.search(r"Selected genres:\s*(\[[^\r\n]+\])", metadata_text)
    clean_match = re.search(r"Clean unique tracks: model pool=([^;]+); train=([^;]+); test=([^\r\n]+)", metadata_text)
    baseline_match = re.search(r"Training majority baseline: ([^;]+)", metadata_text)
    if not selected_match or not clean_match or not baseline_match:
        raise RuntimeError(f"K={k}: could not read class-selection and split metadata.")

    metadata = pd.DataFrame([{
        "k": k,
        "selected_classes": selected_match.group(1),
        "clean_model_pool": clean_match.group(1).strip(),
        "train_tracks": clean_match.group(2).strip(),
        "test_tracks": clean_match.group(3).strip(),
        "majority_baseline": baseline_match.group(1).strip(),
    }])
    return notebook, cv, tuning, test, artist, metadata


def save_results(frames):
    names = ("cv", "tuning", "test", "artist_cv", "metadata")
    for name, frame_list in zip(names, frames):
        combined = pd.concat(frame_list, ignore_index=True)
        combined.to_csv(RESULTS_DIR / f"{name}.csv", index=False)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--k-values",
        nargs="+",
        type=int,
        default=K_VALUES,
        help="TOP_K values to run (default: 5 10 25 50 112).",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Load existing sweep CSVs and skip K values already completed.",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Print the latest progress record and completed K values, then exit.",
    )
    args = parser.parse_args()
    if any(k < 1 or k > 114 for k in args.k_values):
        parser.error("K values must be between 1 and 114.")
    if len(set(args.k_values)) != len(args.k_values):
        parser.error("K values must be unique.")
    return args


def main():
    args = parse_args()
    if not NOTEBOOK_PATH.exists():
        raise FileNotFoundError(f"Notebook not found: {NOTEBOOK_PATH}")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    if args.status:
        progress_path = RESULTS_DIR / "progress.json"
        if progress_path.exists():
            print(progress_path.read_text(encoding="utf-8"))
        else:
            print("No progress record is available.")
        metadata_path = RESULTS_DIR / "metadata.csv"
        if metadata_path.exists():
            completed = sorted(pd.read_csv(metadata_path)["k"].astype(int).unique().tolist())
            print(f"Completed K values: {completed}")
        else:
            print("Completed K values: []")
        return

    collected = {name: [] for name in ("cv", "tuning", "test", "artist_cv", "metadata")}
    if args.resume:
        for name in collected:
            path = RESULTS_DIR / f"{name}.csv"
            if path.exists():
                collected[name].append(pd.read_csv(path))
        completed_k_values = {
            int(k)
            for frame in collected["metadata"]
            for k in frame["k"].tolist()
        }
        args.k_values = [k for k in args.k_values if k not in completed_k_values]
    else:
        completed_k_values = set()

    for k in args.k_values:
        print(f"Running the full notebook with TOP_K={k}...", flush=True)
        notebook, cv, tuning, test, artist, metadata = execute_k(k)
        collected["cv"].append(cv)
        collected["tuning"].append(tuning)
        collected["test"].append(test)
        collected["artist_cv"].append(artist)
        collected["metadata"].append(metadata)
        save_results(tuple(collected.values()))
        completed_k_values.add(k)
        write_progress({
            "status": "completed_k",
            "last_completed_k": k,
            "completed_k_values": sorted(completed_k_values),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })

        best_cv = cv.sort_values("f1_macro_mean", ascending=False).head(3)
        print(f"K={k}: selected {metadata.iloc[0]['selected_classes']}", flush=True)
        print("Top grouped-CV candidates:", flush=True)
        print(best_cv[["model", "feature_set", "accuracy_mean", "f1_macro_mean"]].to_string(index=False), flush=True)
        print("Locked-test finalists:", flush=True)
        print(test[["task", "evidence_type", "accuracy", "f1_macro"]].to_string(index=False), flush=True)

        del notebook
        gc.collect()

    write_progress({
        "status": "all_complete",
        "completed_k_values": sorted(completed_k_values),
        "completed_at": datetime.now(timezone.utc).isoformat(),
    })
    print(f"All K runs complete. Summary CSVs are in {RESULTS_DIR}.")


if __name__ == "__main__":
    main()
