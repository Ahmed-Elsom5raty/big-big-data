import csv
from operator import add
from time import perf_counter

from pyspark.sql import SparkSession
from pyspark.sql.types import IntegerType, LongType, StringType, StructField, StructType


INPUT_PATH = "file:///home/jovyan/data/benchmark_data.csv"
OUTPUT_PATH = "hdfs://namenode:9000/hdfs/results/hourly_trip_counts_by_usertype_rdd"


def main():
    spark = (
        SparkSession.builder.appName("citibike-hourly-trip-counts-rdd")
        .config("spark.hadoop.dfs.replication", "1")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    schema = StructType(
        [
            StructField("start_hour", IntegerType(), nullable=False),
            StructField("usertype", StringType(), nullable=False),
            StructField("trip_count", LongType(), nullable=False),
        ]
    )

    started = perf_counter()

    # Use the same benchmark CSV and task as Pandas and Hadoop Streaming.
    trip_rows = spark.read.option("header", True).schema("start_hour INT, usertype STRING").csv(INPUT_PATH).rdd
    counts_rdd = (
        trip_rows.map(lambda row: ((row["start_hour"], row["usertype"]), 1))
        .reduceByKey(add)
        .map(lambda entry: (entry[0][0], entry[0][1], entry[1]))
    )


    result = spark.createDataFrame(counts_rdd, schema=schema)
    result.write.mode("overwrite").parquet(OUTPUT_PATH)
    elapsed = perf_counter() - started

    saved = spark.read.parquet(OUTPUT_PATH)
    with open("/home/jovyan/data/benchmark_times.csv", "a", newline="", encoding="utf-8") as timing_file:
        if timing_file.tell() == 0:
            timing_file.write("method,execution_time_seconds,total_groups\n")
        timing_writer = csv.writer(timing_file)
        timing_writer.writerow(["PySpark RDD", f"{elapsed:.6f}", saved.count()])
    (saved.orderBy("start_hour", "usertype")
     .coalesce(1)
     .write.mode("overwrite").option("header", True)
     .csv("hdfs://namenode:9000/hdfs/results/pyspark_rdd_result_csv"))
    print(f"Input: {INPUT_PATH}")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Grouped rows: {saved.count():,}")
    print(f"RDD aggregation and output write elapsed seconds: {elapsed:.3f}")

    spark.stop()


if __name__ == "__main__":
    main()
