#!/usr/bin/env python3
"""只读盘点、检索和校验当前项目的 RESOURCE_INDEX.md。仅依赖 Python 3 标准库。"""
import argparse
from collections import Counter
from functools import lru_cache
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

INDEX = "RESOURCE_INDEX.md"
SKIP = {"Binaries", "DerivedDataCache", "Intermediate", "Saved", "node_modules",
        "__pycache__", "Library", "Temp", "obj", "dist", "build", "venv"}
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*$")


def norm(text):
    return unicodedata.normalize("NFC", text).casefold()


def local(name):
    p = Path(name)
    if (not p.parts or p.is_absolute() or "\\" in name or
            any(part.startswith(".") or part in SKIP for part in p.parts)):
        raise ValueError(f"路径不在资源范围内 {name}")
    current = Path()
    for part in p.parts:
        current /= part
        if current.is_symlink():
            raise ValueError(f"不跟随符号链接 {name}")
    if not p.exists():
        raise ValueError(f"路径不存在 {name}")
    return p


def inventory():
    try:
        paths = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "."],
            stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        for root, dirs, files in os.walk("."):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP]
            for file in files:
                yield str(Path(root, file))
    else:
        yield from (os.fsdecode(x) for x in paths.split(b"\0") if x)


def scan(term, limit):
    counts = Counter()
    for name in inventory():
        if norm(term) not in norm(name):
            continue
        try:
            p = local(name)
        except ValueError:
            continue
        if p.is_file():
            counts[(str(p.parent), p.suffix.lower() or "无扩展名")] += 1
    for (folder, ext), count in counts.most_common(limit):
        print(f"{count:5}  {folder}/  {ext}")
    print(f"共 {sum(counts.values())} 个文件，{len(counts)} 组，最多显示 {limit} 组")


@lru_cache(None)
def headings(path):
    result = {}
    fence = None
    with path.open(encoding="utf-8-sig") as f:
        for n, line in enumerate(f, 1):
            marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
            if fence:
                if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), line.strip()):
                    fence = None
            elif marker:
                fence = marker.group(1)
            elif HEADING.match(line):
                title = HEADING.match(line).group(1)
                result.setdefault(title, []).append(n)
    return result


def locate(ref):
    name, sep, title = ref.partition("#")
    path = local(name)
    if not sep:
        return str(path)
    if not title or path.suffix.lower() != ".md" or not path.is_file():
        raise ValueError(f"章节需要 Markdown 文件与完整标题 {ref}")
    matches = headings(path).get(title, [])
    if len(matches) != 1:
        raise ValueError(f"标题匹配 {len(matches)} 次 {ref}")
    return f"{path}:{matches[0]}  {title}"


def rows():
    with local(INDEX).open(encoding="utf-8-sig") as f:
        for n, line in enumerate(f, 1):
            if not line.startswith("|"):
                continue
            fields = [x.strip() for x in line.strip().strip("|").split("|")]
            if fields[0] == "关键词" or re.fullmatch(r":?-+:?", fields[0]):
                continue
            if len(fields) != 4 or not all(fields):
                raise ValueError(f"{INDEX}:{n} 需要四个非空列")
            tags, purpose, paths, rights = fields
            refs = re.findall(r"`([^`]+)`", paths)
            if not 1 <= len(refs) <= 3 or re.sub(r"`[^`]+`", "", paths).strip():
                raise ValueError(f"{INDEX}:{n} 需要 1–3 个用反引号标记、空格分隔的路径")
            yield n, tags, purpose, refs, rights


def lookup(query):
    entries = list(rows())
    if not entries:
        raise ValueError("索引没有任务条目")
    if query is None:
        errors = []
        for n, _, _, refs, _ in entries:
            for ref in refs:
                try:
                    locate(ref)
                except (ValueError, OSError) as exc:
                    errors.append(f"{INDEX}:{n} {exc}")
        if errors:
            raise ValueError("\n".join(errors))
        print(f"已核对 {len(entries)} 项任务，{sum(len(row[3]) for row in entries)} 个路径或章节引用")
        return
    terms = norm(query).split()

    def score(row):
        keys = norm(row[1]).split()
        # Prefer specific phrases, then additional independent matches.
        total = 0
        for term in terms:
            remaining = term
            for key in sorted(keys, key=len, reverse=True):
                if key in remaining:
                    total += len(key) ** 2
                    remaining = remaining.replace(key, " ")
            if remaining == term and len(term) >= 2 and any(term in k for k in keys):
                total += len(term)
        return total

    best = max(entries, key=score)
    if not score(best):
        raise ValueError("没有匹配的关键词，请换词或用 scan 按路径筛选")
    n, tags, purpose, refs, rights = best
    print(f"{INDEX}:{n}  {tags}\n{purpose}  [{rights}]")
    for ref in refs:
        print(locate(ref))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    scan_parser = sub.add_parser("scan", help="仅汇总目录和扩展名，不读取素材内容")
    scan_parser.add_argument("term", nargs="?", default="")
    scan_parser.add_argument("--limit", type=int, choices=range(1, 101), metavar="1..100", default=20)
    sub.add_parser("find", help="返回最匹配的一项任务，最多三个入口").add_argument("terms", nargs="+")
    sub.add_parser("check", help="验证所有本地路径与 Markdown 标题")
    args = parser.parse_args()
    if args.mode == "scan":
        scan(args.term, args.limit)
    else:
        lookup(" ".join(args.terms) if args.mode == "find" else None)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
