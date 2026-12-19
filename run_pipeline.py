import os
import subprocess
import sys
import time
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DBT_DIR = os.path.join(ROOT, "dbt_atmosync")
DBT_EXE = os.path.join(ROOT, ".venv", "Scripts", "dbt.exe")
LOG_FILE = os.path.join(ROOT, "pipeline.log")


def log(message):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run_dbt(command):
    result = subprocess.run(
        [DBT_EXE, command, "--profiles-dir", "."],
        cwd=DBT_DIR,
        capture_output=True,
        text=True,
    )
    status = "OK" if result.returncode == 0 else "FAILED"
    log(f"dbt {command}: {status}")
    if result.returncode != 0:
        log(result.stdout[-1500:])
    return result.returncode == 0


def run_alert():
    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "alert_arbitrage.py")],
        capture_output=True,
        text=True,
    )
    output = (result.stdout + result.stderr).strip().replace("\n", " | ")
    log("alert: " + output)


def run_once():
    if "DBT_PASSWORD" not in os.environ:
        log("DBT_PASSWORD is not set. Stopping.")
        return
    if run_dbt("run"):
        run_dbt("test")
        run_alert()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        minutes = float(sys.argv[1])
        log(f"Scheduler started: running every {minutes} minutes. Press Ctrl+C to stop.")
        while True:
            run_once()
            time.sleep(minutes * 60)
    else:
        run_once()