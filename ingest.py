import json
import pymupdf  # reads the PDF

PDF_FILE = "syllabus.pdf"
CHUNK_WORDS = 300   # words per chunk
OVERLAP = 50        # words shared with the next chunk

doc = pymupdf.open(PDF_FILE)
chunks = []

for page_no, page in enumerate(doc, start=1):
    words = page.get_text().split()
    for start in range(0, len(words), CHUNK_WORDS - OVERLAP):
        text = " ".join(words[start:start + CHUNK_WORDS])
        chunks.append({"page": page_no, "text": text})
        if start + CHUNK_WORDS >= len(words):
            break

with open("chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunks, f, ensure_ascii=False, indent=1)

print("Pages:", len(doc))
print("Chunks:", len(chunks))
