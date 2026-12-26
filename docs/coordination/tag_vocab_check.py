#!/usr/bin/env python3
"""零 token 受控詞表檢查：掃部落格文章 tags，對照首頁主題分類正本。
用法: tag_vocab_check.py [blog-repo路徑]  輸出 JSON 到 stdout。"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home()/"workspace/blog-coordination/blog-repo")
index = (repo/"content/_index.md").read_text(encoding="utf-8")
# 正本：首頁主題分類區塊的 /tags/<詞>/ 連結
vocab = []
for m in re.finditer(r"\[([^\]]+)\]\(/tags/[^)]+/\)", index):
    if m.group(1) not in vocab:
        vocab.append(m.group(1))

def parse_tags(text):
    fm = re.match(r"---\n(.*?)\n---", text, re.S)
    if not fm: return []
    body = fm.group(1)
    m = re.search(r"^tags:\s*\[(.*?)\]\s*$", body, re.M)
    if m:
        return [t.strip().strip("'\"") for t in m.group(1).split(",") if t.strip()]
    m = re.search(r"^tags:\s*\n((?:\s+-\s+.*\n?)+)", body, re.M)
    if m:
        return [re.sub(r"^\s+-\s+", "", ln).strip().strip("'\"") for ln in m.group(1).splitlines() if ln.strip()]
    return []

def parse_title(text):
    m = re.search(r"^title:\s*(.+)$", text, re.M)
    return m.group(1).strip().strip("'\"") if m else ""

posts, counter, out_posts = [], Counter(), defaultdict(list)
for p in sorted((repo/"content/blog").glob("*/index.md")):
    text = p.read_text(encoding="utf-8")
    tags = parse_tags(text)
    title = parse_title(text)
    counter.update(tags)
    out = [t for t in tags if t not in vocab]
    for t in out: out_posts[t].append({"slug": p.parent.name, "title": title})
    posts.append({"slug": p.parent.name, "title": title, "tags": tags, "out_of_vocab": out})

print(json.dumps({
    "vocab": vocab,
    "post_count": len(posts),
    "tag_count": len(counter),
    "in_vocab_used": sorted([t for t in counter if t in vocab]),
    "vocab_unused": [t for t in vocab if t not in counter],
    "out_of_vocab": {t: {"count": counter[t], "posts": out_posts[t]} for t in sorted(out_posts, key=lambda x: -counter[x])},
    "posts_with_out": sum(1 for p in posts if p["out_of_vocab"]),
    "posts": posts,
}, ensure_ascii=False, indent=2))
