import json
import re
from pathlib import Path

INPUT = Path("data/raw/bo_luat_lao_dong.txt")
OUTPUT = Path("data/processed/articles.json")

HEADER = re.compile(r"^Điều\s+(\d+)\s*\.\s*(?:\[\d+\])?\s*(.+)$")
CHAPTER = re.compile(r"^(Chương\s+[IVXLC]+|Mục\s+\d+)\b", re.IGNORECASE)
END_MARK = "XAC THUC VAN BAN HOP NHAT"

def split_articles(text):
    articles = []
    current = None
    in_heading = False #dang o dong ten CHuong/Muc , khong thuoc dieu nao
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if END_MARK in line.upper():
            break
        match = HEADER.match(line)
        # chi nhan dieu co so dung thu tu, trangh nham cau trich dan
        if match and int(match.group(1)) == len(articles) + 1:
            current = {
                "article": int(match.group(1)),
                "title": match.group(2),
                "content": ""
            }
            articles.append(current)
            in_heading = False
        elif CHAPTER.match(line):
            in_heading = True
        elif current and not in_heading:
            current["content"] += line + "\n"
    return articles

def main():
    text = INPUT.read_text(encoding="utf-8-sig")
    articles = split_articles(text)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8")

    print("bo luat goc co 220 dieu")
    print(f"tach duoc {len(articles)} dieu")
    empty = [a["article"] for a in articles if not a["content"]]
    print(f"dieu khong co noi dung: {empty}")


if __name__ == "__main__":
    main()