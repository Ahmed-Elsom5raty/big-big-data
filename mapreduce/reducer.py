#!/usr/bin/env python3
import sys

current_key = None
count = 0

for line in sys.stdin:
    key, value = line.rstrip("\n").split("\t")

    if key == current_key:
        count += int(value)
    else:
        if current_key is not None:
            print("{}\t{}".format(current_key, count))

        current_key = key
        count = int(value)

if current_key is not None:
    print("{}\t{}".format(current_key, count))
