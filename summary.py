import csv

print("| Search | Accuracy | Avg time (s) | Peak memory (MB) | Made up |")
print("|---|---|---|---|---|")
for mode in ["bm25", "hybrid"]:
    with open(f"results_{mode}.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if any(r["correct"] not in ("0", "1") or r["made_up"] not in ("0", "1") for r in rows):
        raise SystemExit(f"Fill 'correct' and 'made_up' with 0 or 1 in results_{mode}.csv")
    n = len(rows)
    accuracy = 100 * sum(int(r["correct"]) for r in rows) / n
    seconds = sum(float(r["seconds"]) for r in rows) / n
    memory = max(int(r["memory_mb"]) for r in rows)
    made_up = sum(int(r["made_up"]) for r in rows)
    print(f"| {mode} | {accuracy:.0f}% | {seconds:.1f} | {memory} | {made_up}/{n} |")
