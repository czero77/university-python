from pathlib import Path
import sys
import os
import math
import re
from collections import defaultdict
from datetime import datetime

clf_pattern = re.compile(
    r"(?P<ip>\S+)\s+"
    r"(?P<client_id>\S+)\s+"
    r"(?P<user>\S+)\s+"
    r"\[(?P<timestamp>[^\]]+)\]\s+"
    r'"(?P<method>\S+)\s+'
    r'(?P<request>[^\s"]+)\s*'
    r'(?P<protocol>[^"]*)"\s+'
    r"(?P<status>\d{3})\s+"
    r"(?P<size>\S+)"
)

def read_data(file_path):
    with open(file_path, encoding="utf-8") as log_file:
        lines = log_file.read()
    return lines

def data_processing(file_path, start_time, end_time):
    size_dict = defaultdict(list)
    error_count = 0

    range_length = 0
    range_error_count = 0
    range_size_dict = defaultdict(list)

    lines = read_data(file_path)
    line_num = 1
    for line in lines:
        if not line.strip():
            continue
        match = clf_pattern.match(line)
        if match:
            log_data = match.groupdict()

            status = int(log_data["status"])

            if log_data["size"] != "-":
                size = int(log_data["size"])
            else:
                size = 0

            size_dict[status].append(size)
            if 400 <= status < 600:
                error_count += 1

            try:
                log_timestamp = datetime.strptime(
                    log_data["timestamp"], "%d/%b/%Y:%H:%M:%S %z"
                )
                if start_time <= log_timestamp <= end_time:
                    range_length += 1
                    range_size_dict[status].append(size)
                    if 400 <= status < 600:
                        range_error_count += 1
            except ValueError:
                print(f"Line {line_num} has an invalid timestamp format")
            line_num += 1
        else:
            print(f"Line {line_num} does not match the CLF format")

    average_size = {k: math.ceil(sum(v) / len(v)) for k, v in size_dict.items()}

    range_average_size = {
        k: math.ceil(sum(v) / len(v)) for k, v in range_size_dict.items()
    }

    return (
        average_size,
        error_count,
        range_length,
        range_average_size,
        range_error_count,
    )


def write_results(
    output_path,
    average_bytes,
    num_of_errors,
    range_length,
    range_average_size,
    range_error_count,
):
    try:
        with open(output_path, "w", encoding="utf-8") as out_file:
            out_file.write("a. Average response size by status code:\n")

            out_file.writelines(
                (
                    f"  Status {status}: {avg_size} bytes\n"
                    for status, avg_size in sorted(average_bytes.items())
                )
            )
            out_file.write(
                f"\nb. Total number of client/server errors (4XX, 5XX): {num_of_errors}\n"
            )

            out_file.write("\nc. Statistics collected within the time range:\n")
            out_file.write(f"  Total requests in range: {range_length}\n")
            out_file.write(f"  Errors (4XX, 5XX) in range: {range_error_count}\n")
            out_file.write("  Average response size by status code in range:\n")
            if range_average_size:
                out_file.writelines(
                    (
                        f"    Status {status}: {avg_size} bytes\n"
                        for status, avg_size in sorted(range_average_size.items())
                    )
                )
            else:
                out_file.write("    No requests found within this time range\n")

        print(f"\nSuccess: Analysis report successfully written to '{output_path}'")
    except OSError as e:
        print(f"Error: Could not write to output file. {e}")


if (
    len(sys.argv) > 1
    and os.path.isfile(sys.argv[1])
    and Path(sys.argv[1]).suffix == ".log"
):
    log_file_path = sys.argv[1]
else:
    sys.exit("Error: Please provide a existing log file path as a command-line argument.")

while True:
    print("Enter time range (Format example: 12/Oct/2025:10:20:48 +0300): ")
    start_time_str = input("Start time: ").strip()
    try:
        start_time = datetime.strptime(start_time_str, "%d/%b/%Y:%H:%M:%S %z")
        break
    except ValueError:
        print("Invalid start time format. Please try again.")
while True:
    end_time_str = input("End time: ").strip()
    try:
        end_time = datetime.strptime(end_time_str, "%d/%b/%Y:%H:%M:%S %z")
        if end_time < start_time:
            print("End time must be after start time. Please try again.")
            continue
        break
    except ValueError:
        print("Invalid end time format. Please try again.")

avg, err, range_len, range_avg, range_err = data_processing(
    log_file_path, start_time, end_time
)

output_file_path = os.path.join(Path(__file__).resolve().parent, "output.txt")
write_results(output_file_path, avg, err, range_len, range_avg, range_err)
