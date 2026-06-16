# File Integrity Monitor

A Python-based File Integrity Monitoring (FIM) tool that detects unauthorized file changes using SHA-256 hashing. The system creates a trusted baseline of file hashes and metadata, then compares future scans against the baseline to identify modified, newly created, or deleted files.

## Features

* SHA-256 file hashing
* File metadata collection (size and last modified time)
* Baseline creation and update
* Detection of:

  * Modified files
  * New files
  * Deleted files
* TXT forensic reports
* CSV forensic reports
* Event logging
* Ignore file patterns
* Command-line interface (CLI)
* Real-time file monitoring using Watchdog

## Technologies Used

* Python 3
* hashlib
* json
* csv
* logging
* argparse
* watchdog

## Project Structure

```text
file-integrity-monitor/
│
├── monitor.py
├── baseline.json
├── ignore.txt
├── requirements.txt
│
├── logs/
│   └── monitor.log
│
├── reports/
│   ├── report_YYYYMMDD_HHMMSS.txt
│   └── report_YYYYMMDD_HHMMSS.csv
│
└── monitored_files/
```

## Installation

Clone the repository:

```bash
git clone https://github.com/dhillon65/file-integrity-monitor.git
cd file-integrity-monitor
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Create Baseline

Creates an initial baseline containing SHA-256 hashes and metadata for all monitored files.

```bash
python monitor.py --create-baseline
```

### Scan for Changes

Compares current files against the baseline.

```bash
python monitor.py --scan
```

### Update Baseline

Updates the baseline after legitimate file changes.

```bash
python monitor.py --update-baseline
```

### Real-Time Monitoring

Starts continuous monitoring of the target directory.

```bash
python monitor.py --watch
```

## Ignore Patterns

Add file patterns to `ignore.txt`:

```text
*.log
*.tmp
*.cache
__pycache__
```

Files matching these patterns will be excluded from monitoring.

## Sample Output

```text
========== RESULTS ==========

[MODIFIED]
sample_files/test1.txt

[NEW]
sample_files/test3.txt

[DELETED]
sample_files/test2.txt
```

## Generated Reports

### Text Report

```text
===================================
FILE INTEGRITY REPORT
===================================

Timestamp: 2026-06-16 17:30:00

MODIFIED FILES:
- test1.txt

NEW FILES:
- test3.txt

DELETED FILES:
- test2.txt
```

### CSV Report

```csv
Timestamp,File,Status
2026-06-16 17:30:00,test1.txt,MODIFIED
2026-06-16 17:30:00,test3.txt,NEW
2026-06-16 17:30:00,test2.txt,DELETED
```

## Security Concepts Demonstrated

* File Integrity Monitoring (FIM)
* Cryptographic Hashing
* Digital Forensics
* Security Auditing
* Incident Detection
* Integrity Verification
* Real-Time Monitoring

## Future Enhancements

* Email alerts
* Database logging
* Web dashboard
* Multi-directory monitoring
* Hash algorithm selection (SHA-256, SHA-512, MD5)
* Scheduled scans

## Resume Description

Developed a Python-based File Integrity Monitoring (FIM) solution that uses SHA-256 hashing to detect unauthorized file modifications, additions, and deletions. Implemented metadata tracking, real-time monitoring, forensic report generation, logging, and baseline management to support digital forensic and cybersecurity operations.
