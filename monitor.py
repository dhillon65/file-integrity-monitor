import os
import json
import csv
import time
import fnmatch
import hashlib
import logging
import argparse

from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


# ==========================================
# CONFIGURATION
# ==========================================

MONITOR_DIR = "monitored_files"
BASELINE_FILE = "baseline.json"
REPORTS_DIR = "reports"
LOG_DIR = "logs"
IGNORE_FILE = "ignore.txt"

os.makedirs(MONITOR_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "monitor.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==========================================
# HASHING
# ==========================================

def calculate_hash(file_path):
    """
    Calculate SHA-256 hash.
    """
    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as file:
            while chunk := file.read(4096):
                sha256.update(chunk)

        return sha256.hexdigest()

    except Exception as e:
        logging.error(f"Hash error: {file_path} | {e}")
        return None


# ==========================================
# IGNORE PATTERNS
# ==========================================

def load_ignore_patterns():
    if not os.path.exists(IGNORE_FILE):
        return []

    with open(IGNORE_FILE, "r") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def should_ignore(file_path, patterns):
    filename = os.path.basename(file_path)

    for pattern in patterns:
        if fnmatch.fnmatch(filename, pattern):
            return True

    return False


# ==========================================
# FILE METADATA
# ==========================================

def get_file_metadata(file_path):

    file_hash = calculate_hash(file_path)

    if not file_hash:
        return None

    stats = os.stat(file_path)

    return {
        "hash": file_hash,
        "size": stats.st_size,
        "last_modified": stats.st_mtime
    }


# ==========================================
# SCAN DIRECTORY
# ==========================================

def scan_directory(directory):

    patterns = load_ignore_patterns()

    results = {}

    for root, _, files in os.walk(directory):

        for file in files:

            path = os.path.join(root, file)

            if should_ignore(path, patterns):
                continue

            metadata = get_file_metadata(path)

            if metadata:
                results[path] = metadata

    return results


# ==========================================
# BASELINE OPERATIONS
# ==========================================

def create_baseline():

    data = scan_directory(MONITOR_DIR)

    with open(BASELINE_FILE, "w") as file:
        json.dump(data, file, indent=4)

    logging.info("Baseline created")

    print(
        f"[+] Baseline created with "
        f"{len(data)} files."
    )


def update_baseline():

    data = scan_directory(MONITOR_DIR)

    with open(BASELINE_FILE, "w") as file:
        json.dump(data, file, indent=4)

    logging.info("Baseline updated")

    print("[+] Baseline updated successfully.")


def load_baseline():

    if not os.path.exists(BASELINE_FILE):
        print("[!] Baseline not found.")
        return None

    with open(BASELINE_FILE, "r") as file:
        return json.load(file)


# ==========================================
# REPORT GENERATION
# ==========================================

def generate_text_report(
    modified,
    new,
    deleted
):

    timestamp = datetime.now()

    filename = os.path.join(
        REPORTS_DIR,
        f"report_{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
    )

    with open(filename, "w") as report:

        report.write("=" * 50 + "\n")
        report.write("FILE INTEGRITY REPORT\n")
        report.write("=" * 50 + "\n\n")

        report.write(
            f"Timestamp: "
            f"{timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        )

        report.write("MODIFIED FILES:\n")

        if modified:
            for file in modified:
                report.write(f"- {file}\n")
        else:
            report.write("None\n")

        report.write("\nNEW FILES:\n")

        if new:
            for file in new:
                report.write(f"- {file}\n")
        else:
            report.write("None\n")

        report.write("\nDELETED FILES:\n")

        if deleted:
            for file in deleted:
                report.write(f"- {file}\n")
        else:
            report.write("None\n")


def generate_csv_report(
    modified,
    new,
    deleted
):

    timestamp = datetime.now()

    filename = os.path.join(
        REPORTS_DIR,
        f"report_{timestamp.strftime('%Y%m%d_%H%M%S')}.csv"
    )

    with open(
        filename,
        "w",
        newline=""
    ) as csv_file:

        writer = csv.writer(csv_file)

        writer.writerow(
            ["Timestamp", "File", "Status"]
        )

        for file in modified:
            writer.writerow(
                [timestamp, file, "MODIFIED"]
            )

        for file in new:
            writer.writerow(
                [timestamp, file, "NEW"]
            )

        for file in deleted:
            writer.writerow(
                [timestamp, file, "DELETED"]
            )


# ==========================================
# INTEGRITY CHECK
# ==========================================

def check_integrity():

    baseline = load_baseline()

    if baseline is None:
        return

    current = scan_directory(MONITOR_DIR)

    modified = []
    new = []
    deleted = []

    for path, metadata in current.items():

        if path not in baseline:
            new.append(path)

        else:

            if (
                metadata["hash"]
                != baseline[path]["hash"]
            ):
                modified.append(path)

    for path in baseline:

        if path not in current:
            deleted.append(path)

    print("\n========== RESULTS ==========")

    if modified:
        print("\n[MODIFIED]")
        for file in modified:
            print(file)
            logging.warning(
                f"Modified file: {file}"
            )

    if new:
        print("\n[NEW]")
        for file in new:
            print(file)
            logging.warning(
                f"New file: {file}"
            )

    if deleted:
        print("\n[DELETED]")
        for file in deleted:
            print(file)
            logging.warning(
                f"Deleted file: {file}"
            )

    if not modified and not new and not deleted:
        print(
            "\n[+] No integrity violations found."
        )

    generate_text_report(
        modified,
        new,
        deleted
    )

    generate_csv_report(
        modified,
        new,
        deleted
    )

    print(
        "\n[+] Reports generated successfully."
    )


# ==========================================
# REAL-TIME MONITORING
# ==========================================

class IntegrityHandler(
    FileSystemEventHandler
):

    def on_modified(self, event):

        if event.is_directory:
            return

        print(
            f"[ALERT] Modified: "
            f"{event.src_path}"
        )

        logging.warning(
            f"Modified: {event.src_path}"
        )

    def on_created(self, event):

        if event.is_directory:
            return

        print(
            f"[ALERT] New File: "
            f"{event.src_path}"
        )

        logging.warning(
            f"Created: {event.src_path}"
        )

    def on_deleted(self, event):

        if event.is_directory:
            return

        print(
            f"[ALERT] Deleted: "
            f"{event.src_path}"
        )

        logging.warning(
            f"Deleted: {event.src_path}"
        )


def start_monitor():

    event_handler = IntegrityHandler()

    observer = Observer()

    observer.schedule(
        event_handler,
        MONITOR_DIR,
        recursive=True
    )

    observer.start()

    print(
        f"[*] Monitoring '{MONITOR_DIR}'..."
    )

    try:

        while True:
            time.sleep(1)

    except KeyboardInterrupt:

        observer.stop()

        print("\nMonitoring stopped.")

    observer.join()


# ==========================================
# CLI
# ==========================================

def main():

    parser = argparse.ArgumentParser(
        description="File Integrity Monitor"
    )

    parser.add_argument(
        "--create-baseline",
        action="store_true",
        help="Create initial baseline"
    )

    parser.add_argument(
        "--scan",
        action="store_true",
        help="Scan for changes"
    )

    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="Update baseline"
    )

    parser.add_argument(
        "--watch",
        action="store_true",
        help="Real-time monitoring"
    )

    args = parser.parse_args()

    if args.create_baseline:
        create_baseline()

    elif args.scan:
        check_integrity()

    elif args.update_baseline:
        update_baseline()

    elif args.watch:
        start_monitor()

    else:
        parser.print_help()


if __name__ == "__main__":
    main()