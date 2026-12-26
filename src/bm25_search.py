import csv
import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

ARTICLES = Path("data/processed/articles.json")
QUESTIONS = Path("data/test_questions.csv")


def tokenize(text):
    # Viết thường, tách theo âm tiết, bỏ dấu câu
    return re.findall(r"\w+", text.lower())


def build_index(articles):
    corpus = [tokenize(a["title"] + " " + a["content"]) for a in articles]
    return BM25Okapi(corpus)


def search(question, index, articles, k=5):
    scores = index.get_scores(tokenize(question))
    top = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    return [articles[i] for i in top]


def main():
    articles = json.loads(ARTICLES.read_text(encoding="utf-8"))
    index = build_index(articles)
    with QUESTIONS.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    hits = 0
    for row in rows:
        expected = int(row["article"])
        found = [a["article"] for a in search(row["question"], index, articles)]
        if expected in found:
            hits += 1
        else:
            print(f"SAI: {row['question']} | đúng: {expected} | tìm ra: {found}")

    print(f"Recall@5 = {hits}/{len(rows)} = {hits / len(rows):.1%}")


if __name__ == "__main__":
    main()