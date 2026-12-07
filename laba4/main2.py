from pathlib import Path
import shutil
import sys
import os


def extract_zip():
    if (
        len(sys.argv) > 1
        and os.path.isfile(sys.argv[1])
        and Path(sys.argv[1]).suffix.lower() == ".zip"
    ):
        zip_path = Path(sys.argv[1])
        extract_dir = zip_path.stem
        os.makedirs(extract_dir, exist_ok=True)
        shutil.unpack_archive(zip_path, extract_dir)
    else:
        return None
    return extract_dir


def calculate_total_size(directory):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(directory):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)
    return total_size


extract_dir = extract_zip()
if extract_dir:
    total_size = calculate_total_size(extract_dir)
    print(f"Total size: {total_size} bytes")
else:
    sys.exit("Provide a valid .zip file as a command line argument.")
shutil.rmtree(extract_dir)
