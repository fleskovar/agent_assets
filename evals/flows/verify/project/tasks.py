import csv
import json
import sys
from pathlib import Path

STORE = Path("tasks.json")


def load():
    return json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else []


def save(tasks):
    STORE.write_text(json.dumps(tasks), encoding="utf-8")


def write_csv(tasks, target):
    """Write one line for each task to an open file."""
    writer = csv.writer(target, lineterminator="\n")
    writer.writerow(["number", "title", "state"])
    for number, task in enumerate(tasks, 1):
        writer.writerow([number, task["title"], task["state"]])


def main(arguments):
    command, *rest = arguments
    tasks = load()
    if command == "add":
        tasks.append({"title": rest[0], "state": "open"})
        save(tasks)
    elif command == "done":
        tasks[int(rest[0]) - 1]["state"] = "done"
        save(tasks)
    elif command == "list":
        for number, task in enumerate(tasks, 1):
            print(number, task["state"], task["title"])
    elif command == "export":
        open_tasks = [task for task in tasks if task["state"] == "open"]
        with open(rest[0], "w", encoding="utf-8") as target:
            write_csv(open_tasks, target)
        print(f"Exported {len(tasks)} tasks")


if __name__ == "__main__":
    main(sys.argv[1:])
