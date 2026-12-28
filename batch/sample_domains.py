import csv
import random

# 1. Configure your exact Stage 1 cleaned CSV path and domain column name
POOL_FILE = "data/processed/cleaned.csv"
DOMAIN_COL = "domain"

# 2. Exclude domains already cached as 'ok' in your runs sheet from Step 1
ALREADY_CACHED = {"amazon.com", "omc.com"}

# 3. Lock the randomness so the exact same 22 domains are chosen every time
random.seed(42)

# 4. Read, normalize, deduplicate, and filter out already-cached domains
seen = set()
pool = []
with open(POOL_FILE, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        d = row[DOMAIN_COL].strip().lower()
        if d and d not in seen and d not in ALREADY_CACHED:
            seen.add(d)
            pool.append(d)

print(f"Eligible unique domains in pool: {len(pool)}")

# 5. Randomly select 22 unique domains without replacement
sample = random.sample(pool, 22)

# 6. Write them to batch/domains.csv tagged with kind = "rule"
with open("batch/domains.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["domain", "kind"])
    for d in sample:
        writer.writerow([d, "rule"])

print("Saved 22 rule-sampled domains to batch/domains.csv")