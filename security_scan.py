# security_scan.py — скрипт для локального запуска SAST + SCA и сохранения JSON-отчетов
# (используется в GH Actions через `python security_scan.py` OR можно запускать локально)
import subprocess
import json
import sys

def run_bandit():
    print("Running bandit...")
    try:
        subprocess.run(["bandit", "-r", ".", "-f", "json", "-o", "bandit-report.json"], check=True)
        print("bandit done -> bandit-report.json")
    except subprocess.CalledProcessError:
        print("bandit failed", file=sys.stderr)

def run_pip_audit():
    print("Running pip-audit...")
    try:
        subprocess.run(["pip-audit", "-f", "json", "-o", "pip-audit-report.json"], check=True)
        print("pip-audit done -> pip-audit-report.json")
    except subprocess.CalledProcessError:
        print("pip-audit failed", file=sys.stderr)

if __name__ == "__main__":
    run_bandit()
    run_pip_audit()
