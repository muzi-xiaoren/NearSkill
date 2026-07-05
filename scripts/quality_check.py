#!/usr/bin/env python3
"""对生成的目标 SKILL.md 做启发式质量自检（Phase 4 用）。

用法:
    python3 scripts/quality_check.py <SKILL.md路径>

逐项检查保真度记分卡里能自动化的部分，输出 PASS/WARN/FAIL。
注意：这是启发式检查，最终判定仍需独立子 agent 打分（见 fidelity-scorecard.md）。
"""
import re
import sys
from pathlib import Path


def count_models(text: str) -> int:
    """数 '## 心智模型' 段落下的 '### N.' 或 '### 名称' 三级标题。"""
    m = re.search(r"##\s*心智模型(.*?)(?=\n##\s|\Z)", text, re.S)
    if not m:
        return 0
    return len(re.findall(r"^###\s+", m.group(1), re.M))


def has_section(text: str, *keywords: str) -> bool:
    return any(re.search(r"^#{1,3}.*" + re.escape(k), text, re.M) for k in keywords)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"[!] 找不到文件: {path}")
        sys.exit(1)
    text = path.read_text(encoding="utf-8")

    checks = []

    # 1. 心智模型数量 3-7
    n = count_models(text)
    checks.append(("心智模型数量(3-7)", "PASS" if 3 <= n <= 7 else "FAIL", f"检出 {n} 个"))

    # 2. 表达 DNA
    checks.append(("表达 DNA", "PASS" if has_section(text, "表达 DNA", "表达DNA") else "FAIL", ""))

    # 3. 自我认知偏差地图（本类 Skill 特有）
    checks.append(("自我认知偏差地图", "PASS" if has_section(text, "自我认知偏差", "偏差地图") else "WARN", "观察模式可为'我眼中的TA'"))

    # 4. 诚实边界 + 萃取时间
    has_boundary = has_section(text, "诚实边界")
    has_time = bool(re.search(r"萃取时间|信息截止|调研时间|截止[:：]", text))
    checks.append(("诚实边界", "PASS" if has_boundary else "FAIL", ""))
    checks.append(("含萃取时间", "PASS" if has_time else "WARN", "诚实边界应标注信息截止时间"))

    # 5. 价值观 / 愿望区分
    has_receipt = bool(re.search(r"行为收据|愿望", text))
    checks.append(("价值观-愿望区分", "PASS" if has_receipt else "WARN", "价值观应与'愿望'分开标注"))

    # 6. 防漂移（角色扮演规则）
    checks.append(("防漂移/角色扮演规则", "PASS" if has_section(text, "角色扮演规则") else "FAIL", ""))

    # 7. Agentic Protocol
    checks.append(("回答工作流(Agentic Protocol)", "PASS" if has_section(text, "回答工作流", "Agentic Protocol") else "WARN", ""))

    # 8. frontmatter description 长度
    fm = re.search(r"^---\s*\n(.*?)\n---", text, re.S)
    desc_ok, desc_note = True, ""
    if fm:
        dm = re.search(r"description:\s*\|?\s*\n?(.*?)(?=\n[a-zA-Z_]+:|\Z)", fm.group(1), re.S)
        if dm:
            dlen = len(dm.group(1))
            desc_ok = dlen <= 1024
            desc_note = f"{dlen} 字符 (上限 1024)"
    checks.append(("description 长度", "PASS" if desc_ok else "FAIL", desc_note))

    # 输出
    print(f"\n质量自检: {path.name}\n" + "=" * 40)
    width = max(len(c[0]) for c in checks)
    fails = warns = 0
    for name, status, note in checks:
        icon = {"PASS": "✅", "WARN": "⚠️ ", "FAIL": "❌"}[status]
        print(f"{icon} {name.ljust(width)}  {note}")
        fails += status == "FAIL"
        warns += status == "WARN"
    print("=" * 40)
    print(f"结果: {len(checks)-fails-warns} PASS / {warns} WARN / {fails} FAIL")
    if fails:
        print("→ 有 FAIL 项，回对应 Phase 修复后重跑。")
    elif warns:
        print("→ 无 FAIL；WARN 项请人工确认是否适用。")
    else:
        print("→ 自动项全过。仍需独立子 agent 做行为测试(见 fidelity-scorecard.md)。")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
