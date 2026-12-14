#!/usr/bin/env python3
import sys
import csv

reader = csv.reader(sys.stdin)

for row in reader:
    if len(row) < 2:
        continue

    hour = row[0].strip()
    usertype = row[1].strip()

    if hour == "start_hour":
        continue

    if hour and usertype:
        print("{},{}\t1".format(hour, usertype))
