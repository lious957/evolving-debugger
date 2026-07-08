#!/usr/bin/env python3
"""检查知识库状态，分析案例分布，当积累足够案例时生成进化建议。"""

import json
from collections import Counter
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).parent.parent / "knowledge"
CASES_FILE = KNOWLEDGE_DIR / "cases.jsonl"
EVOLVE_THRESHOLD = 10


def load_cases() -> list[dict]:
    if not CASES_FILE.exists():
        return []
    cases = []
    for line in CASES_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            cases.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return cases


def analyze(cases: list[dict]) -> None:
    total = len(cases)
    print(f"知识库案例总数: {total}")
    print(f"进化阈值: {EVOLVE_THRESHOLD}")
    print()

    if total == 0:
        print("知识库为空，开始排查问题后会自动归档案例。")
        return

    # 标签频率
    tag_counter: Counter[str] = Counter()
    for case in cases:
        for tag in case.get("tags", []):
            tag_counter[tag] += 1

    print("== 高频标签 Top 5 ==")
    for tag, count in tag_counter.most_common(5):
        print(f"  {tag}: {count} 次")
    print()

    # 日期分布
    date_counter: Counter[str] = Counter()
    for case in cases:
        date = case.get("date", "unknown")
        month = date[:7] if len(date) >= 7 else date
        date_counter[month] += 1

    print("== 按月分布 ==")
    for month in sorted(date_counter):
        print(f"  {month}: {date_counter[month]} 条")
    print()

    # 进化建议
    if total >= EVOLVE_THRESHOLD:
        print("== 进化建议 ==")
        print(f"知识库已有 {total} 条案例，建议分析以下模式：")
        top_tags = [t for t, _ in tag_counter.most_common(3)]
        print(f"  - 高频问题类型: {', '.join(top_tags)}")
        print("  - 检查是否有重复根因模式，可提炼为快速判断规则")
        print("  - 检查是否有常见误判路径，可加入 SKILL.md 的排查提示")
        print()
        print("下一步：人工审核后，将规律写入 SKILL.md 的「常见模式」章节。")
    else:
        remaining = EVOLVE_THRESHOLD - total
        print(f"再积累 {remaining} 条案例后，将触发进化分析。")


def main() -> None:
    cases = load_cases()
    analyze(cases)


if __name__ == "__main__":
    main()
