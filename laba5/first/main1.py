from pathlib import Path
import json
import csv
import sys
import os

FIELDS = ["id", "name", "age", "position", "salary", "remote"]


def convert_bool(value):
    if value == "true":
        return True
    elif value == "false":
        return False
    else:
        raise ValueError(f"Invalid boolean value: {value}")


def convert_csv_to_json(csv_file, json_file):
    if not os.path.exists(csv_file):
        raise ValueError(f"CSV file '{csv_file}' does not exist.")
    data = read_csv_file(csv_file)
    
    rows = []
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
    with open(json_file, "w", encoding="utf-8") as json_f:
        json.dump(rows, json_f, ensure_ascii=False, indent=4)


def read_json_file(path):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
        return data


def read_csv_file(path):
    with open(path, encoding="utf-8", newline="") as file:
        data = csv.DictReader(file)
        if data.fieldnames != FIELDS:
            raise ValueError(f"CSV file '{path}' has incorrect fields.")
        rows = list(data)
        return rows


def convert_json_to_csv(json_file, csv_file):
    if not os.path.exists(json_file):
        raise ValueError(f"JSON file '{json_file}' does not exist.")

    data = read_json_file(json_file)
    rows = []
    for row in data:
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

    with open(csv_file, "w", encoding="utf-8", newline="") as csv_f:
        writer = csv.DictWriter(csv_f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def compare_csv_files(file1, file2):
    if not os.path.exists(file1):
        raise ValueError(f"CSV file '{file1}' does not exist.")
    if not os.path.exists(file2):
        raise ValueError(f"CSV file '{file2}' does not exist.")
    with (
        open(file1, encoding="utf-8", newline="") as f1,
        open(file2, encoding="utf-8", newline="") as f2,
    ):
        reader1 = csv.reader(f1)
        reader2 = csv.reader(f2)
        if list(reader1) != list(reader2):
            return False
    return True


scripts_dir = Path(__file__).resolve().parent
try:
    convert_csv_to_json(
        os.path.join(scripts_dir, "employees.csv"),
        os.path.join(scripts_dir, "employees.json"),
    )
    convert_json_to_csv(
        os.path.join(scripts_dir, "employees.json"),
        os.path.join(scripts_dir, "employees_restored.csv"),
    )
    print(
        compare_csv_files(
            os.path.join(scripts_dir, "employees.csv"),
            os.path.join(scripts_dir, "employees_restored.csv"),
        )
    )
except (ValueError, TypeError, KeyError, FileNotFoundError, json.JSONDecodeError) as e:
    sys.exit(f"Error: {e}")