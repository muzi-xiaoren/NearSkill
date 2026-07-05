#!/usr/bin/env python3
"""汇总 references/research/ 下四路萃取的落盘文件，输出 Phase 1.5 检查点用的摘要。

用法:
    python3 scripts/merge_research.py <skill目录>

扫描 <skill目录>/references/research/01-05.md，统计每一路的条目数、
"事实/愿望/存疑"标记占比，并列出候选特质，供三角验证检查点使用。
"""
import re
import sys
from pathlib import Path

FILES = {
    "01-interview.md": "访谈 / 自访谈",
    "02-corpus.md": "私人语料",
    "03-360.md": "360 侧写",
    "04-scenarios.md": "情景推演",
    "05-gaps.md": "自我认知偏差",
}

# 落盘约定：条目用列表项(- / *)或有序号，标记用「事实」「愿望」「存疑」等关键词
TAG_PATTERNS = {
    "事实": re.compile(r"事实|✓|有例子|有收据"),
    "愿望": re.compile(r"愿望|美化|无例子|无收据"),
    "存疑": re.compile(r"存疑|冲突|矛盾|❗|⚠️"),
}
ITEM_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\S")


def analyze(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    items = [ln for ln in lines if ITEM_RE.match(ln)]
    tags = {k: sum(1 for ln in items if p.search(ln)) for k, p in TAG_PATTERNS.items()}
    return len(items), tags


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    research = Path(sys.argv[1]) / "references" / "research"
    if not research.is_dir():
        print(f"[!] 找不到目录: {research}")
        sys.exit(1)

    print("\n| 来路 | 文件 | 条目数 | 事实 | 愿望 | 存疑/冲突 |")
    print("|------|------|--------|------|------|-----------|")
    total = 0
    missing = []
    for fname, label in FILES.items():
        fpath = research / fname
        if not fpath.exists():
            missing.append(f"{label} ({fname})")
            print(f"| {label} | {fname} | — 未落盘 — | | | |")
            continue
        n, tags = analyze(fpath)
        total += n
        print(f"| {label} | {fname} | {n} | {tags['事实']} | {tags['愿望']} | {tags['存疑']} |")

    print(f"\n合计条目: {total}")
    if total < 10:
        print("⚠️ 可用证据 <10 条：素材偏少，建议降低模型数量(2-3个)、加大诚实边界篇幅。")
    if missing:
        print("⚠️ 以下来路尚未落盘：\n  - " + "\n  - ".join(missing))
    print("\n下一步：人工核对候选特质的跨来源印证情况 → Phase 1.5 三角验证检查点。")


if __name__ == "__main__":
    main()
