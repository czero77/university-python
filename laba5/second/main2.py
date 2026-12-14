import json
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

FIELDS_JSON = ["id", "name", "city"]
FIELDS_CSV = ["order_id", "customer_id", "date", "status"]

VALID_STATUSES = ["completed", "cancelled", "pending"]


def read_json_file(json_file):
    with open(json_file, encoding="utf-8") as file:
        data = json.load(file)
        if data:
            for item in data:
                if set(item) != set(FIELDS_JSON):
                    raise ValueError(f"JSON file '{json_file}' has incorrect fields.")
        else:
            raise ValueError(f"JSON file '{json_file}' is empty.")
        return data


def read_csv_file(csv_file):
    with open(csv_file, encoding="utf-8", newline="") as file:
        data = csv.DictReader(file)
        if data.fieldnames != FIELDS_CSV:
            raise ValueError(f"CSV file '{csv_file}' has incorrect fields.")
        rows = list(data)
        order_ids = set()
        for row in rows:
            order_id = int(row["order_id"])
            if order_id in order_ids:
                raise ValueError(
                    f"Duplicate order_id '{order_id}' in CSV file '{csv_file}'."
                )
            if row["status"] not in VALID_STATUSES:
                raise ValueError(f"Invalid status {row['status']} for order_id {order_id}")
            order_ids.add(order_id)
        return rows


def proccess_data(csv_file, json_file):
    data_csv = read_csv_file(csv_file)
    data_json = read_json_file(json_file)
    customers = defaultdict(list)
    customer_orders_info = defaultdict(list)
    try:
        ids = [int(row["id"]) for row in data_json]
        for row in data_csv:
            customer_id = int(row["customer_id"])
            if customer_id not in ids:
                raise KeyError(f"Customer ID '{customer_id}' in CSV file does not exist in JSON file.")
            customers[customer_id].append(row)
    except ValueError as e:
        raise ValueError(f"Error converting data: {e}")

    for id in ids:
        cnt_orders = 0
        cnt_completed = 0
        if id not in customers:
            customer_orders_info[id].append(
                {"orders_quantity": cnt_orders, "orders_completed": cnt_completed}
            )
            continue
        for row in customers[id]:
            cnt_orders += 1
            if row["status"] == "completed":
                cnt_completed += 1
        customer_orders_info[id].append(
            {"orders_quantity": cnt_orders, "orders_completed": cnt_completed}
        )
    return ids, customer_orders_info


def write_json_file(json_file, ids, customer_orders_info):
    with open(json_file, "w", encoding="utf-8") as file:
        data = {
            id: {
                "orders_quantity": customer_orders_info[id][0]["orders_quantity"],
                "orders_completed": customer_orders_info[id][0]["orders_completed"],
            }
            for id in ids
        }
        json.dump(data, file, ensure_ascii=False, indent=4)


script_dir = Path(__file__).resolve().parent
csv_file = os.path.join(script_dir, "orders.csv")
json_file = os.path.join(script_dir, "customers.json")
output_json_file = os.path.join(script_dir, "data.json")
try:
    write_json_file(
        output_json_file,
        *proccess_data(csv_file, json_file),
    )
except (FileNotFoundError, ValueError, KeyError, json.JSONDecodeError) as e:
    sys.exit(f"Error: {e}")
