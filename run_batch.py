import csv
import json
import sys
import time
import requests

URL = "http://localhost:5678/webhook/research"  # production URL from Step 1
TIMEOUT_SECONDS = 300  # raised to survive slow LLM responses
SLEEP_SECONDS = 3      # polite pacing to avoid rate limits

dry_run = "--dry" in sys.argv

with open("batch/domains.csv", newline="", encoding="utf-8") as f:
    domains = [r["domain"].strip() for r in csv.DictReader(f) if r["domain"].strip()]

if dry_run:
    domains = domains[:2]
    out_path = "batch/dry_run_results.jsonl"
    print("Running 2-domain DRY RUN...")
else:
    out_path = "batch/results.jsonl"
    print(f"Running full {len(domains)}-domain batch...")

with open(out_path, "w", encoding="utf-8") as out:
    for i, d in enumerate(domains, 1):
        t0 = time.time()
        try:
            r = requests.post(URL, json={"domain": d}, timeout=TIMEOUT_SECONDS)
            row = {
                "domain": d,
                "http": r.status_code,
                "seconds": round(time.time() - t0, 1),
                "body": r.text,
            }
        except Exception as e:
            row = {
                "domain": d,
                "http": None,
                "seconds": round(time.time() - t0, 1),
                "body": f"ERROR: {e}",
            }
        out.write(json.dumps(row) + "\n")
        out.flush()
        print(f"{i:>2}/{len(domains)} {d:<32} HTTP={row['http']} {row['seconds']}s")
        if i < len(domains):
            time.sleep(SLEEP_SECONDS)

print(f"Done. Saved to {out_path}")