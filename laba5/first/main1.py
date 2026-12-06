from pathlib import Path
import json
import csv
import sys
import os


FIELDS = ["id", "name", "age", "position", "salary", "remote"]


def convert_bool(value):
    if value.lower() == "true":
        return True
    elif value.lower() == "false":
        return False
    else:
        raise ValueError(f"Invalid boolean value: {value}")


def convert_csv_to_json(csv_file, json_file):
    if not os.path.exists(csv_file):
        sys.exit(f"CSV file '{csv_file}' does not exist.")
    with open(csv_file, encoding="utf-8", newline="") as file:
        data = csv.DictReader(file)
        if data.fieldnames != FIELDS:
            sys.exit(f"CSV file '{csv_file}' has incorrect fields.")
        rows = []
        try:
            for row in data:
                rows.append(
                    {
                        "id": int(row["id"]),
                        "name": row["name"],
                        "age": int(row["age"]),
                        "job": {
                            "position": row["position"],
                            "salary": int(row["salary"]),
                        },
                        "remote": convert_bool(row["remote"]),
                    }
                )
        except ValueError as e:
            sys.exit(f"Error converting data: {e}")
        with open(json_file, "w", encoding="utf-8") as json_f:
            json.dump(rows, json_f, ensure_ascii=False, indent=4)


def convert_json_to_csv(json_file, csv_file):
    if not os.path.exists(json_file):
        sys.exit(f"JSON file '{json_file}' does not exist.")
    with open(json_file, encoding="utf-8") as file:
        data = json.load(file)
        rows = []
        for row in data:
            try:
                if (
                    not isinstance(row["id"], int)
                    or not isinstance(row["age"], int)
                    or not isinstance(row["job"]["salary"], int)
                ):
                    raise TypeError("ID, age, and salary must be integers.")
                if not isinstance(row["name"], str) or not isinstance(
                    row["job"]["position"], str
                ):
                    raise TypeError("Name and position must be strings.")
                if not isinstance(row["remote"], bool):
                    raise TypeError("Remote must be a boolean.")
                rows.append(
                    {
                        "id": row["id"],
                        "name": row["name"],
                        "age": row["age"],
                        "position": row["job"]["position"],
                        "salary": row["job"]["salary"],
                        "remote": str(row["remote"]).lower(),
                    }
                )
            except KeyError as e:
                sys.exit(f"Missing key in JSON data: {e}")
            except ValueError as e:
                sys.exit(f"Error in JSON data: {e}")

        with open(csv_file, "w", encoding="utf-8", newline="") as csv_f:
            writer = csv.DictWriter(csv_f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)


def compare_csv_files(file1, file2):
    if not os.path.exists(file1):
        sys.exit(f"CSV file '{file1}' does not exist.")
    if not os.path.exists(file2):
        sys.exit(f"CSV file '{file2}' does not exist.")
    with (
        open(file1, encoding="utf-8", newline="") as f1,
        open(file2, encoding="utf-8", newline="") as f2,
    ):
        reader1 = csv.reader(f1)
        reader2 = csv.reader(f2)
        for row1, row2 in zip(reader1, reader2):
            if row1 != row2:
                return False
    return True


convert_csv_to_json(
    Path(__file__).resolve().parent / "employees.csv",
    Path(__file__).resolve().parent / "employees.json",
)
convert_json_to_csv(
    Path(__file__).resolve().parent / "employees.json",
    Path(__file__).resolve().parent / "employees_restored.csv",
)
print(
    compare_csv_files(
        Path(__file__).resolve().parent / "employees.csv",
        Path(__file__).resolve().parent / "employees_restored.csv",
    )
)
