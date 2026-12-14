# How to Run --- Hadoop MapReduce (Citi Bike)

This guide explains how to build the custom Hadoop NodeManager image,
start the Docker services, run the Hadoop Streaming job, and access its
output.

## 1. Open the project directory

Run these commands from the project root:

``` bash
cd ~/Work/Projects/big-big-data
```

## 2. Validate the Docker Compose configuration

Checks that the Compose file is valid before building or starting
containers.

``` bash
docker compose config --quiet
```

## 3. Build the custom NodeManager image

Builds the NodeManager image with Python 3.4. Hadoop Streaming runs the
Python mapper, combiner, and reducer on the NodeManager.

``` bash
docker compose build nodemanager
```

## 4. Start the project services

Starts Jupyter and its Compose dependencies, including the Hadoop and
Spark services.

``` bash
docker compose up -d jupyter
```

## 5. Open Jupyter

Open this address in a browser:

``` text
http://localhost:8888
```

The project notebook is available through the mounted `notebooks`
directory.

## 6. Run the Hadoop Streaming job

Run this command from the project root. It executes the project script
inside the NameNode container.

``` bash
time docker compose exec -T namenode bash /runner/run_hadoop_streaming.sh
```

The script performs these actions:

1.  Checks whether `/input/benchmark_data.csv` exists in HDFS; if it
    does not, uploads the CSV from the mounted input directory.
2.  Removes the previous output directory so Hadoop can write a fresh
    result.
3.  Runs Hadoop Streaming with:
    -   `mapper.py` as the mapper.
    -   `reducer.py` as the combiner.
    -   `reducer.py` as the reducer.
4.  Exports the HDFS output to `data/hadoop_result.tsv` on the host.
5.  Measures the Hadoop Streaming job duration and writes it to
    `data/hadoop_time.txt`.

## 7. Output files

After a successful run, these files are available in the project `data/`
directory:

  -----------------------------------------------------------------------
  File                                Description
  ----------------------------------- -----------------------------------
  `hadoop_result.tsv`                 Raw tab-separated Hadoop output
                                      exported from HDFS

  `hadoop_time.txt`                   Measured Hadoop Streaming execution
                                      time in seconds
  -----------------------------------------------------------------------

The output directory in HDFS is:

``` text
/output/citibike-hour-usertype
```

## 8. Load Hadoop results in Jupyter

Run this cell in the project notebook to load and format the Hadoop
result:

``` python
# Read Hadoop Streaming output
import pandas as pd

hadoop_raw = pd.read_csv(
    "/home/jovyan/data/hadoop_result.tsv",
    sep="\\t",
    header=None,
    names=["key", "trip_count"]
)

hadoop_result = hadoop_raw.copy()
hadoop_result[["start_hour", "usertype"]] = (
    hadoop_result["key"].str.split(",", n=1, expand=True)
)

hadoop_result["start_hour"] = hadoop_result["start_hour"].astype(int)
hadoop_result["trip_count"] = hadoop_result["trip_count"].astype(int)

hadoop_result = (
    hadoop_result[["start_hour", "usertype", "trip_count"]]
    .sort_values(["start_hour", "usertype"])
    .reset_index(drop=True)
)

hadoop_result.head()
```

## 9. Read the measured Hadoop execution time in Jupyter

``` python
# Read the execution time written by the run script
hadoop_time = float(
    open("/home/jovyan/data/hadoop_time.txt").read().strip()
)

print(f"Hadoop Streaming execution time: {hadoop_time:.4f} seconds")
```

Use `hadoop_time` when adding the Hadoop Streaming row to the benchmark
table.

## 10. Stop the services

Stops and removes the Compose containers and network. Named Docker
volumes are retained unless explicitly removed.

``` bash
docker compose down
```

## Important notes

-   Run Docker Compose commands from the project root
    (`~/Work/Projects/big-big-data`).
-   The custom NodeManager image must be built before starting the
    services for the first time, or after changing its Dockerfile.
-   The Hadoop script deletes the previous HDFS output directory before
    each run.
-   The script only uploads `benchmark_data.csv` when the HDFS input
    path does not already exist. If the local dataset changes and you
    need Hadoop to use the new version, remove the old HDFS input first:

``` bash
# Remove the existing HDFS input so the run script uploads the current local CSV
docker compose exec namenode hdfs dfs -rm -f /input/benchmark_data.csv
```

-   Keep the Hadoop result and timing files in `data/` if the notebook
    still needs them for comparison.
