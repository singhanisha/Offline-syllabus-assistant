import csv
from rag import answer, embed_scores

with open("questions.csv", encoding="utf-8-sig") as f:
    questions = list(csv.DictReader(f))

embed_scores("warm up")  # load the embedding model before timing starts

for mode in ["bm25", "hybrid"]:
    with open(f"results_{mode}.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["no", "type", "question", "expected", "expected_page", "answer",
                      "pages_used", "seconds", "memory_mb", "correct", "made_up"])
        for n, q in enumerate(questions, 1):
            text, found, seconds, memory = answer(q["question"], mode)
            pages = " ".join(str(c["page"]) for c in found)
            out.writerow([n, q["type"], q["question"], q["expected"], q["page"],
                          text, pages, seconds, memory, "", ""])
            f.flush()
            print(mode, n, seconds, "s")
