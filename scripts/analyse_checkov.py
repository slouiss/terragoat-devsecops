import json
from collections import Counter
from pathlib import Path
import csv

REPORT = Path("reports/checkov-before.json/results_json.json")

with REPORT.open(encoding="utf-8") as f:
    data = json.load(f)

# Checkov peut produire soit un dictionnaire, soit une liste de rapports
reports = data if isinstance(data, list) else [data]

failed = []

for report in reports:
    results = report.get("results", {})
    failed.extend(results.get("failed_checks", []))

print("=" * 60)
print("Analyse Checkov")
print("=" * 60)
print()

print(f"Nombre de vulnérabilités : {len(failed)}")
print()

files = Counter()
checks = Counter()
severity = Counter()
rows = []

for item in failed:
    file_path = item.get("file_path", "Inconnu")
    check_id = item.get("check_id", "N/A")
    check_name = item.get("check_name", "")
    sev = item.get("severity") or "UNKNOWN"
    resource = item.get("resource", "N/A")

    files[file_path] += 1
    checks[f"{check_id} - {check_name}"] += 1
    severity[sev] += 1

    rows.append([
        check_id,
        check_name,
        sev,
        resource,
        file_path
    ])

print("========== Vulnérabilités par fichier ==========")
for file_path, count in files.most_common():
    print(f"{count:3d}  {file_path}")

print()
print("========== Top 25 des règles ==========")
for check, count in checks.most_common(25):
    print(f"{count:3d}  {check}")

print()
print("========== Répartition par sévérité ==========")
for sev, count in severity.most_common():
    print(f"{sev:10} : {count}")

csv_path = Path("reports/checkov-analysis.csv")

with csv_path.open("w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow([
        "Check ID",
        "Nom",
        "Sévérité",
        "Ressource",
        "Fichier"
    ])
    writer.writerows(rows)

print()
print("CSV généré :", csv_path)