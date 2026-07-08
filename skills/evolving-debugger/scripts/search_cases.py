#!/usr/bin/env python3
"""搜索知识库中的历史案例，按关键词匹配评分排序输出。"""

import json
import sys
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).parent.parent / "knowledge"
CASES_FILE = KNOWLEDGE_DIR / "cases.jsonl"


def tokenize(text: str) -> set[str]:
    """简单分词：按空格、标点拆分，转小写，过滤短词。"""
    separators = set(" \t\n.,;:!?/\\-_=+[]{}()<>\"'`@#$%^&*~")
    for sep in separators:
        text = text.replace(sep, " ")
    return {w.lower() for w in text.split() if len(w) >= 2}


def score_case(query_tokens: set[str], case: dict) -> float:
    """计算查询与案例的相似度（0~1）。"""
    case_text = " ".join(
        [
            case.get("symptom", ""),
            case.get("error_msg", ""),
            case.get("root_cause", ""),
            case.get("solution", ""),
            *case.get("tags", []),
        ]
    )
    case_tokens = tokenize(case_text)
    if not case_tokens:
        return 0.0
    overlap = query_tokens & case_tokens
    return len(overlap) / max(len(query_tokens), 1)


def search(query: str, threshold: float = 0.3) -> list[tuple[float, dict]]:
    """搜索案例，返回超过阈值的匹配结果，按分数降序。"""
    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    results = []
    if not CASES_FILE.exists():
        return results

    for line in CASES_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError:
            continue
        s = score_case(query_tokens, case)
        if s >= threshold:
            results.append((s, case))

    results.sort(key=lambda x: x[0], reverse=True)
    return results


def main() -> None:
    if len(sys.argv) < 2:
        print("用法: search_cases.py <关键词> [阈值]")
        print("示例: search_cases.py '502 nginx timeout'")
        sys.exit(1)

    query = sys.argv[1]
    threshold = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
    results = search(query, threshold)

    if not results:
        print(f"未找到相似案例（查询: {query!r}）")
        return

    print(f"找到 {len(results)} 个相似案例：\n")
    for i, (score, case) in enumerate(results, 1):
        print(f"[{i}] 相似度: {score:.2f}  |  日期: {case.get('date', '?')}")
        print(f"    症状: {case.get('symptom', '')}")
        print(f"    根因: {case.get('root_cause', '')}")
        print(f"    方案: {case.get('solution', '')}")
        print(f"    标签: {', '.join(case.get('tags', []))}")
        print()


if __name__ == "__main__":
    main()
