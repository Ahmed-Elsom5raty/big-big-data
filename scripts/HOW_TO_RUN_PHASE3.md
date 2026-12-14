# Phase 3: run and compare the implementations

Run the commands from the repository root. This task counts trips by
`(start_hour, usertype)`. The repository's Hadoop and Pandas outputs use
`data/benchmark_data.csv` (about 26 MB); use that same input for each method
when comparing timings. The full three-month CSVs are in `data/` as well.

## 1. Start Hadoop and Spark

```bash
docker compose config --quiet
docker compose build nodemanager
docker compose up -d jupyter
```

All Phase 3 implementations now read the same `data/benchmark_data.csv` file.
The Spark containers have this file mounted at `/home/jovyan/data/benchmark_data.csv`.
No Phase 2 Parquet output is required for this comparison.

## 2. Run Hadoop Streaming

```bash
time docker compose exec -T namenode bash /runner/run_hadoop_streaming.sh
```

This writes `data/hadoop_result.tsv` and `data/hadoop_time.txt`. The streaming
script uploads `data/benchmark_data.csv` to HDFS if the input is not already
there. To force it to use the current local CSV after changing that file:

```bash
docker compose exec namenode hdfs dfs -rm -f /input/benchmark_data.csv
```

## 3. Run the Spark implementations

Run each sequentially. Each script writes its grouped Parquet output to HDFS,
exports a one-part CSV result there, prints its elapsed time, and appends its
timing and group count to `data/benchmark_times.csv`.

```bash
docker compose exec -T jupyter spark-submit --master spark://spark-master:7077 /home/jovyan/work/pyspark_rdd_hourly_trip_counts.py
docker compose exec -T namenode hdfs dfs -getmerge /hdfs/results/pyspark_rdd_result_csv /input/pyspark_rdd_result.csv

docker compose exec -T jupyter spark-submit --master spark://spark-master:7077 /home/jovyan/work/pyspark_dataframe_hourly_trip_counts.py
docker compose exec -T namenode hdfs dfs -getmerge /hdfs/results/pyspark_dataframe_result_csv /input/pyspark_dataframe_result.csv
```

## 4. Compare correctness and performance

```bash
python3 scripts/compare_phase3.py
```

The script lists Pandas, Hadoop Streaming, PySpark RDD, and PySpark DataFrame.
It compares each generated result group-by-group against Pandas, reports
missing/extra or incorrect groups, and writes `data/phase3_comparison.csv`.
PySpark rows show `not run` until each Spark output CSV is exported. Runtime is
read from `data/benchmark_times.csv`.

`benchmark_times.csv` currently has earlier Pandas, local MapReduce, and Hadoop
measurements. Spark scripts append their timings when run. If you rerun a
method, remove its old timing row first so the comparison uses one run per
method. For a separate timing run file, copy the header and chosen measurement
rows to another CSV and pass it with `--times path/to/times.csv`.

## Notes for interpreting results

- The benchmark CSV has about 1.98 million rows (about 26 MB): it exceeds the
brief's recommended 500,000 records, though it is below the optional 200 MB
size target. State this dataset size and note the scale limitation in the report.
- Spark timings include reading the benchmark CSV and writing the grouped
Parquet result; the existing Pandas/Hadoop timings came from earlier runs and
may use different timing boundaries. For fair timing claims, rerun all methods
with equivalent timing boundaries and clearly state what each timer includes.
