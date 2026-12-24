#!/usr/bin/env python3
"""部落格上稿前防重複檢查（零 token）。
用法:
  blog_publish_guard.py <repo路徑>                 # 全站掃重複標題
  blog_publish_guard.py <repo路徑> --title "標題"   # 上稿前查此標題是否已存在
  blog_publish_guard.py <repo路徑> --slug xxx      # 上稿前查此 slug 是否已存在
exit 0=無重複, 1=發現重複(勿上稿), 2=用法錯誤
"""
import sys, os, re, glob
from collections import defaultdict

def titles(repo):
    out = {}
    for p in sorted(glob.glob(os.path.join(repo, "content/blog/*/index.md"))):
        slug = os.path.basename(os.path.dirname(p))
        head = open(p, encoding="utf-8", errors="ignore").read(2000)
        m = re.search(r"^title:\s*[\"']?(.+?)[\"']?\s*$", head, re.M)
        out[slug] = m.group(1).strip() if m else ""
    return out

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    repo, args = sys.argv[1], sys.argv[2:]
    t = titles(repo)
    if "--title" in args:
        q = args[args.index("--title") + 1].strip()
        hit = [s for s, v in t.items() if v == q]
        print(f"標題「{q}」" + (f"已存在於 slug: {', '.join(hit)} —— 勿重複上稿" if hit else "未上線，可上稿"))
        return 1 if hit else 0
    if "--slug" in args:
        q = args[args.index("--slug") + 1].strip()
        print(f"slug「{q}」" + ("已存在 —— 勿重複上稿" if q in t else "未使用，可上稿"))
        return 1 if q in t else 0
    by = defaultdict(list)
    for s, v in t.items():
        if v: by[v].append(s)
    dup = {k: v for k, v in by.items() if len(v) > 1}
    print(f"全站 {len(t)} 篇，重複標題 {len(dup)} 組")
    for k, v in dup.items():
        print(f"  重複: 「{k}」 -> {', '.join(v)}")
    return 1 if dup else 0

if __name__ == "__main__":
    sys.exit(main())
