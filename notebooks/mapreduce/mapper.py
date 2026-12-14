
import sys
import csv

reader = csv.DictReader(sys.stdin)

for row in reader:
    hour = row["start_hour"]
    usertype = row["usertype"]

    if hour and usertype:
        print(f"{hour},{usertype}\t1")
