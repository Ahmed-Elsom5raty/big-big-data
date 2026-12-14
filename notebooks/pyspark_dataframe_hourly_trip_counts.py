import csv
from time import perf_counter

from pyspark.sql import SparkSession, functions as F


INPUT_PATH = "file:///home/jovyan/data/benchmark_data.csv"
OUTPUT_PATH = "hdfs://namenode:9000/hdfs/results/hourly_trip_counts_by_usertype"


def main():
    spark = (
        SparkSession.builder.appName("citibike-hourly-trip-counts")
        .config("spark.hadoop.dfs.replication", "1")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    # All Phase 3 methods read the same benchmark CSV and columns.
    trips = spark.read.option("header", True).schema("start_hour INT, usertype STRING").csv(INPUT_PATH)

    hourly_counts = (
        trips.groupBy("start_hour", "usertype")
        .agg(F.count(F.lit(1)).alias("trip_count"))
    )

    # The timed action includes reading the benchmark CSV, aggregation,
    # and writing the grouped Parquet result to HDFS.
    started = perf_counter()
    hourly_counts.write.mode("overwrite").parquet(OUTPUT_PATH)
    elapsed = perf_counter() - started

    saved = spark.read.parquet(OUTPUT_PATH)
    with open("/home/jovyan/data/benchmark_times.csv", "a", newline="", encoding="utf-8") as timing_file:
        if timing_file.tell() == 0:
            timing_file.write("method,execution_time_seconds,total_groups\n")
        timing_writer = csv.writer(timing_file)
        timing_writer.writerow(["PySpark DataFrame", f"{elapsed:.6f}", saved.count()])
    (saved.orderBy("start_hour", "usertype")
     .coalesce(1)
     .write.mode("overwrite").option("header", True)
     .csv("hdfs://namenode:9000/hdfs/results/pyspark_dataframe_result_csv"))
    print(f"Input: {INPUT_PATH}")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Grouped rows: {saved.count():,}")
    print(f"Aggregation and output write elapsed seconds: {elapsed:.3f}")

    spark.stop()


if __name__ == "__main__":
    main()
