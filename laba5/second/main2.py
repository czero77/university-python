import json
import csv
import os
from collections import defaultdict
from pathlib import Path

FIELDS_JSON = ["id", "name", "city"]
FIELDS_CSV = ["order_id", "customer_id", "date", "status"]


def read_json_file(json_file):
    with open(json_file, encoding="utf-8") as file:
        data = json.load(file)
        if data:
            if not all(field in FIELDS_JSON for field in data[0]):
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
            order_id = row["order_id"]
            if order_id in order_ids:
                raise ValueError(
                    f"Duplicate order_id '{order_id}' in CSV file '{csv_file}'."
                )
            order_ids.add(order_id)
        return rows


def proccess_data(data_csv, data_json):
    customers = defaultdict(list)
    customer_orders_info = defaultdict(list)
    ids = [int(row["id"]) for row in data_json]
    try:
        for row in data_csv:
            customer_id = int(row["customer_id"])
            if customer_id not in ids:
                raise ValueError(
                    f"Customer ID '{customer_id}' in CSV file does not exist in JSON file."
                )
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
        *proccess_data(read_csv_file(csv_file), read_json_file(json_file)),
    )
except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
    print(f"Error: {e}")
