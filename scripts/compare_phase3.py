#!/usr/bin/env python3
"""Compare Phase 3 hourly-trip-count outputs and recorded runtimes.

Run from the repository root. Result files may be CSV (Pandas/Spark) or TSV
(Hadoop Streaming), with columns start_hour, usertype, trip_count. A Hadoop
key column such as "17,Subscriber" is accepted as well.
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_counts(path):
    counts = {}
    with path.open(newline="", encoding="utf-8") as stream:
        sample = stream.read(4096)
        stream.seek(0)
        if not sample:
            return counts
        first_line = sample.splitlines()[0]
        if "\t" in first_line:
            for line in stream:
                key_text, count = line.rstrip("\n").split("\t", 1)
                hour, usertype = key_text.split(",", 1)
                key = (int(hour), usertype.strip())
                if key in counts:
                    raise ValueError(f"Duplicate result group {key} in {path}")
                counts[key] = int(count)
            return counts

        for row in csv.DictReader(stream):
            if "key" in row and row.get("start_hour") is None:
                hour, usertype = row["key"].split(",", 1)
                count = row.get("trip_count") or row.get("count")
            else:
                hour, usertype = row["start_hour"], row["usertype"]
                count = row.get("trip_count") or row.get("count")
            key = (int(hour), usertype.strip())
            if key in counts:
                raise ValueError(f"Duplicate result group {key} in {path}")
            counts[key] = int(count)
    return counts


def read_times(path):
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as stream:
        return {row["method"]: float(row["execution_time_seconds"])
                for row in csv.DictReader(stream)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--times", type=Path, help="timing CSV; defaults to data/benchmark_times.csv")
    parser.add_argument("--output", type=Path, help="comparison CSV; defaults to data/phase3_comparison.csv")
    args = parser.parse_args()
    data_dir = args.data_dir
    times = read_times(args.times or data_dir / "benchmark_times.csv")
    files = [
        ("Pandas", data_dir / "pandas_result.csv"),
        ("Hadoop Streaming", data_dir / "hadoop_result.tsv"),
        ("PySpark RDD", data_dir / "pyspark_rdd_result.csv"),
        ("PySpark DataFrame", data_dir / "pyspark_dataframe_result.csv"),
    ]
    available = [(name, path, read_counts(path)) for name, path in files if path.exists()]
    if not available:
        raise SystemExit(f"No result files found in {data_dir}")
    by_name = {name: (path, result) for name, path, result in available}
    reference_name, _, reference = next(
        ((name, path, result) for name, path, result in available if name == "Pandas"),
        available[0],
    )
    output = args.output or data_dir / "phase3_comparison.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, expected_path in files:
        if name not in by_name:
            rows.append({
                "method": name, "execution_time_seconds": f"{times[name]:.6f}" if name in times else "",
                "groups": "", "reference": reference_name, "matching": "not run",
                "mismatched_groups": "", "missing_groups": "", "extra_groups": "",
                "result_file": expected_path.name,
            })
            continue
        path, result = by_name[name]
        keys = set(reference) | set(result)
        mismatches = sum(reference.get(key) != result.get(key) for key in keys)
        rows.append({
            "method": name,
            "execution_time_seconds": f"{times[name]:.6f}" if name in times else "",
            "groups": len(result),
            "reference": reference_name,
            "matching": "yes" if mismatches == 0 else "no",
            "mismatched_groups": mismatches,
            "missing_groups": len(set(reference) - set(result)),
            "extra_groups": len(set(result) - set(reference)),
            "result_file": path.name,
        })
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Reference result: {reference_name} ({len(reference)} groups)")
    print(f"{'Method':22} {'Seconds':>12} {'Groups':>8} {'Correct':>9} {'Mismatches':>12}")
    for row in rows:
        print(f"{row['method']:22} {row['execution_time_seconds']:>12} {str(row['groups']):>8} {row['matching']:>9} {str(row['mismatched_groups']):>12}")
    print(f"Saved detailed comparison to {output}")
    if len(available) < 4:
        print("Rows marked 'not run' will be filled in when their result CSVs are generated.")


if __name__ == "__main__":
    main()
