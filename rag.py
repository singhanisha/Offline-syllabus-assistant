import json, re, time
import numpy as np
import psutil
import requests
from rank_bm25 import BM25Okapi

SERVER = "http://127.0.0.1:8080/v1/chat/completions"
TOP_K = 3  # number of chunks sent to the model

with open("chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

bm25 = BM25Okapi([tokens(c["text"]) for c in chunks])
embedder, vectors = None, None

def embed_scores(question):
    global embedder, vectors
    if embedder is None:  # loaded only on first use
        from fastembed import TextEmbedding
        embedder = TextEmbedding("BAAI/bge-small-en-v1.5")
        vectors = np.array(list(embedder.embed([c["text"] for c in chunks])))
    q = np.array(list(embedder.query_embed(question))[0])
    return vectors @ q

def search(question, mode):
    scores = bm25.get_scores(tokens(question))
    order = np.argsort(scores)[::-1]
    if mode == "hybrid":  # combine keyword rank and meaning rank
        order2 = np.argsort(embed_scores(question))[::-1]
        total = np.zeros(len(chunks))
        for ranking in (order, order2):
            for rank, i in enumerate(ranking):
                total[i] += 1 / (60 + rank)
        order = np.argsort(total)[::-1]
    return [chunks[i] for i in order[:TOP_K]]

def memory_mb():
    used = psutil.Process().memory_info().rss
    for p in psutil.process_iter(["name", "memory_info"]):
        if "llama-server" in (p.info["name"] or "") and p.info["memory_info"]:
            used += p.info["memory_info"].rss
    return round(used / 1024 / 1024)

def answer(question, mode="bm25"):
    start = time.time()
    found = search(question, mode)
    context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in found)
    system = ("Answer only from the context. Keep it short and mention the page number. "
              "If the answer is not in the context, reply exactly: Not found in the document.")
    reply = requests.post(SERVER, json={
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        "temperature": 0,
        "cache_prompt": False,
        "max_tokens": 300,
        "chat_template_kwargs": {"enable_thinking": False},
    }, timeout=300)
    reply.raise_for_status()
    text = reply.json()["choices"][0]["message"]["content"]
    return text, found, round(time.time() - start, 1), memory_mb()
