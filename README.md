# Offline Syllabus Assistant

A question answering assistant over the AICTE model curriculum for B.Tech AI and Data Science (157 pages). The model runs on the laptop with no paid API and no cloud model, and every answer shows the PDF page and passage it was given.

## Run it (Windows, about 10 minutes plus download time)

1. Install Python 3.10, then in this folder run `python -m pip install -r requirements.txt`
2. Download the **Windows x64 CPU** zip from https://github.com/ggml-org/llama.cpp/releases and extract it into this folder.
3. Download the `Q4_K_M` file from https://huggingface.co/lmstudio-community/Qwen3.5-2B-GGUF/tree/main into this folder.
4. Build the search index: `python ingest.py`
5. Start the model: `.\llama-server.exe -m .\Qwen3.5-2B-Q4_K_M.gguf -c 4096 -t 4 --port 8080`
6. In a second window: `python server.py`, then open http://127.0.0.1:5000

Hybrid search downloads a small embedding model the first time. After that it works offline.

## How it works

`React UI -> server.py -> rag.py -> llama-server`

- `ingest.py` splits each PDF page into chunks of up to 300 words with 50 words overlap.
- `rag.py` picks the top 3 chunks (keyword or hybrid search) and asks the model to answer only from them.
- `web/` is the React interface. `web/dist` is already built, so Node is not needed to run it.

## Evaluation

25 questions: 10 easy, 10 hard, 5 not in the document. Change tested: keyword (BM25) search vs hybrid (BM25 + bge-small embeddings) search.

| Search | Accuracy | Avg time (s) | Peak memory (MB) | Made up |
|---|---|---|---|---|
| Keyword (before) | 60% | 7.9 | 7334 | 5/25 |
| Hybrid (after) | 84% | 8.2 | 3355 | 3/25 |

Test laptop: Intel i7-1360P, 16 GB RAM, CPU only, 4 threads.

- Answers were marked with AI help against the PDF.
- The PDF gives two different numbers for two questions (Q10, Q12). Either was accepted.
- The keyword run's memory peak came early and later fell to about 2.7 GB, so the memory figures are not a fair comparison.

Run again with `python evaluate.py`, mark `correct` and `made_up` (0 or 1) in the result files, then `python summary.py`. Note that `evaluate.py` overwrites the result files.

## Three worst failures (hybrid)

| Question | Failure | Next fix |
|---|---|---|
| Design Thinking credits | Said 2, correct is 1, although the right page was retrieved | Store credits as a separate field |
| IoT course semester | Read "L: 3" as 3rd semester, correct is V | Add the semester name to every chunk |
| Physics-I + Chemistry-I credits | Physics page not retrieved, so no total | Search each course separately |

## Tools used

Claude (code, UI, questions and marking help), Chatgpt, llama.cpp, Qwen3.5-2B, PyMuPDF, rank-bm25, fastembed, React, Vite.
