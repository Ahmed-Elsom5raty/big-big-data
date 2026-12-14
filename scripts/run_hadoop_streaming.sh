#!/usr/bin/env bash
set -euo pipefail

INPUT="/input/benchmark_data.csv"
OUTPUT="/output/citibike-hour-usertype"
STREAMING_JAR="/opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.4.1.jar"

echo "Checking Hadoop input..."

hdfs dfs -test -e "$INPUT" || {
    echo "Uploading benchmark_data.csv to HDFS..."
    hdfs dfs -put /input/benchmark_data.csv "$INPUT"
}

echo "Removing previous output if it exists..."
hdfs dfs -rm -r -f "$OUTPUT" >/dev/null 2>&1 || true

echo "Running Hadoop Streaming..."

START_TIME=$(date +%s.%N)

hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.name=citibike-hour-usertype-count \
    -files /scripts/mapper.py,/scripts/reducer.py \
    -mapper "python3.4 mapper.py" \
    -combiner "python3.4 reducer.py" \
    -reducer "python3.4 reducer.py" \
    -input "$INPUT" \
    -output "$OUTPUT"

END_TIME=$(date +%s.%N)
HADOOP_TIME=$(awk "BEGIN {print $END_TIME - $START_TIME}")

echo "$HADOOP_TIME" > /input/hadoop_time.txt
echo "Hadoop execution time: $HADOOP_TIME seconds"

echo "Exporting Hadoop result..."
hdfs dfs -cat "$OUTPUT/part-*" > /input/hadoop_result.tsv

echo "Hadoop Streaming completed successfully."
echo "Result saved to data/hadoop_result.tsv on the host."
