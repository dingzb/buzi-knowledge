#!/usr/bin/env python3
"""Buzi v0.1 document generator.

Generates lesson plans, slide outlines, questions, and handouts from knowledge base
and records each generation in SQLite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

_LIB = Path(__file__).resolve().parent.parent.parent / "lib"
sys.path.insert(0, str(_LIB))
from kb_storage import KBStorage  # noqa: E402


def slugify(name: str) -> str:
    name = re.sub(r"[\\/:*?\"<>|]+", "-", name.strip())
    name = re.sub(r"\s+", "-", name)
    return name[:80] or "untitled"


def load_knowledge(kb_root: Path) -> list[dict]:
    path = kb_root / "index" / "knowledge.json"
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--type", default="lesson-plan",
        choices=["lesson-plan", "slide-outline", "questions", "handout"]
    )
    parser.add_argument("--topic", required=True)
    parser.add_argument("--kb-root", default="knowledge-base")
    args = parser.parse_args()

    kb_root = Path(args.kb_root).resolve()
    storage = KBStorage(kb_root)

    out_dir = kb_root / "40_generation" / args.type
    out_dir.mkdir(parents=True, exist_ok=True)
    knowledge = load_knowledge(kb_root)
    topic_lower = args.topic.lower()
    related = [
        k for k in knowledge
        if topic_lower in k.get("title", "").lower()
        or topic_lower in k.get("path", "").lower()
    ]

    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    title = f"{args.topic}-{args.type}"
    out_path = out_dir / f"{slugify(title)}.md"

    related_md = "\n".join(
        f"- [{k.get('title')}]({Path(k.get('path')).as_posix()})"
        for k in related[:20]
    ) or "- 暂无精确匹配条目，建议先更新索引或补充知识库。"

    if args.type == "lesson-plan":
        body = f"""# {args.topic} 教案草稿

## 生成信息

- 类型：教案
- 生成时间：{now}

## 相关知识库条目

{related_md}

## 教学目标

- 待补充

## 教学重点

- 待补充

## 教学难点

- 待补充

## 课堂流程

### 导入

### 新课讲解

### 例题讲解

### 课堂练习

### 总结

## 教师经验引用

待从 `30_memory/` 补充。
"""
    elif args.type == "slide-outline":
        body = f"""# {args.topic} 课件大纲

## 相关知识库条目

{related_md}

## 页面结构

1. 标题页
2. 情境导入
3. 核心概念
4. 例题/案例
5. 易错点
6. 课堂练习
7. 总结
"""
    elif args.type == "questions":
        body = f"""# {args.topic} 试题草稿

## 相关知识库条目

{related_md}

## 选择题

## 填空题

## 解答题

## 参考答案
"""
    else:
        body = f"""# {args.topic} 讲义草稿

## 相关知识库条目

{related_md}

## 知识梳理

## 例题

## 练习

## 总结
"""

    out_path.write_text(body, encoding="utf-8")

    storage.insert_generation(
        gen_type=args.type,
        topic=args.topic,
        path=out_path,
        related_count=len(related),
    )

    print(json.dumps({"generated": str(out_path)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
