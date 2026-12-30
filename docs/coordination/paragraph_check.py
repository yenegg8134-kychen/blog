#!/usr/bin/env python3
"""段落壓縮守門（2026/12/28 元老糾正後建立，零 token）。

為什麼：Google Doc 匯出 markdown 常缺段間空行，多段會黏成一大段，
讀者負擔大、看不到重點。韓國 AI 記績效篇壓縮版最長一段 1,221 字，
修好後最長 431 字；全站 33 篇現況最長 690 字。故以 700 字為攔截線：
超過即 FAIL（疑似黏段，逐段補空行後重跑），550 字以上只 WARN 提醒目視。

用法：
  paragraph_check.py <index.md> [...]        檢查指定檔
  paragraph_check.py --repo <blog-repo>      掃全站 content/blog/*/index.md
  paragraph_check.py --limit 700 <檔>        自訂攔截線
Exit code：有 FAIL 回 1，否則 0。
"""
import argparse
import pathlib
import re
import sys

SKIP_PREFIXES = ("#", "|", "- ", "* ", ">", "!", "{{<", "```")


def body_paragraphs(text: str):
    text = re.sub(r"^---.*?---\s*", "", text, flags=re.S)
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return [p for p in paras if not p.startswith(SKIP_PREFIXES)]


def check(path: pathlib.Path, limit: int, warn: int):
    paras = body_paragraphs(path.read_text(encoding="utf-8", errors="ignore"))
    fails, warns = [], []
    for i, p in enumerate(paras, 1):
        n = len(p)
        if n > limit:
            fails.append((i, n, p[:40].replace("\n", " ")))
        elif n > warn:
            warns.append((i, n, p[:40].replace("\n", " ")))
    return len(paras), fails, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--repo")
    ap.add_argument("--limit", type=int, default=700)
    ap.add_argument("--warn", type=int, default=550)
    args = ap.parse_args()

    if args.repo:
        paths = sorted(pathlib.Path(args.repo).glob("content/blog/*/index.md"))
    else:
        paths = [pathlib.Path(f) for f in args.files]
    if not paths:
        print("沒有要檢查的檔案")
        return 2

    total_fail = 0
    for path in paths:
        n_paras, fails, warns = check(path, args.limit, args.warn)
        label = path.parent.name if path.name == "index.md" else path.name
        for i, n, head in fails:
            total_fail += 1
            print(f"FAIL {label} 第{i}段 {n}字（>{args.limit}，疑似黏段）：{head}…")
        for i, n, head in warns:
            print(f"WARN {label} 第{i}段 {n}字（>{args.warn}，請目視）：{head}…")
        if not fails and not warns:
            print(f"OK   {label} 共{n_paras}段")
    print(f"檢查 {len(paths)} 篇，FAIL {total_fail} 段")
    return 1 if total_fail else 0


if __name__ == "__main__":
    sys.exit(main())
