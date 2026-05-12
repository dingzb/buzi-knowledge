#!/usr/bin/env python3
"""Buzi v0.1 knowledge builder.

Creates lightweight knowledge entries from source Markdown and records them in SQLite.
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


def extract_headings(markdown: str) -> list[tuple[int, str]]:
    headings = []
    for line in markdown.splitlines():
        m = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if m:
            title = m.group(2).strip()
            if title:
                headings.append((len(m.group(1)), title))
    return headings


def chunk_by_heading(markdown: str) -> dict[str, str]:
    lines = markdown.splitlines()
    chunks: dict[str, list[str]] = {}
    current = "概览"
    chunks[current] = []
    for line in lines:
        m = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if m:
            current = m.group(2).strip()
            chunks.setdefault(current, [])
        chunks[current].append(line)
    return {k: "\n".join(v).strip() for k, v in chunks.items() if "\n".join(v).strip()}


def build_from_source(source_dir: Path, kb_root: Path, storage: KBStorage) -> dict:
    source_md = source_dir / "source.md"
    metadata_path = source_dir / "metadata.json"
    if not source_md.exists():
        raise FileNotFoundError(source_md)

    markdown = source_md.read_text(encoding="utf-8", errors="replace")
    metadata = {}
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    source_slug = metadata.get("slug") or source_dir.name
    out_root = kb_root / "20_knowledge" / "uncategorized" / source_slug
    topics_dir = out_root / "topics"
    topics_dir.mkdir(parents=True, exist_ok=True)

    headings = extract_headings(markdown)
    chunks = chunk_by_heading(markdown)

    now_iso = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    overview = f"""# {metadata.get('title', source_slug)}

## 类型

初步知识概览

## 来源文档

- `{source_dir.as_posix()}/source.md`
- 原始文件：`{metadata.get('original_path', metadata.get('source_file', ''))}`

## 初步标题结构

"""
    for level, title in headings[:80]:
        overview += f"- {'  ' * (level - 1)}{title}\n"
    overview += f"\n## 构建信息\n\n- 构建时间：{now_iso}\n- 构建策略：buzi-v0.1 heading-based\n"
    (out_root / "overview.md").write_text(overview, encoding="utf-8")

    title_display = metadata.get("title", source_slug)
    storage.insert_knowledge(
        title=title_display,
        source_slug=source_slug,
        path=out_root / "overview.md",
        category="uncategorized",
    )

    topic_files = []
    for title, body in list(chunks.items())[:50]:
        filename = slugify(title) + ".md"
        path = topics_dir / filename
        content = f"""# {title}

## 类型

待分类知识条目

## 内容

{body[:4000]}

## 教学用途

待补充。

## 关联知识点

待补充。

## 来源文档

- `{source_dir.as_posix()}/source.md`

## 备注

该条目由 buzi-kb-builder v0.1 基于标题自动生成，需要后续人工或 LLM 精细整理。
"""
        path.write_text(content, encoding="utf-8")
        topic_files.append(str(path))
        storage.insert_knowledge(
            title=title,
            source_slug=source_slug,
            path=path,
            category="uncategorized",
        )

    return {
        "source": str(source_dir),
        "output": str(out_root),
        "topics": topic_files,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kb-root", default="knowledge-base")
    parser.add_argument("--source", default=None)
    args = parser.parse_args()

    kb_root = Path(args.kb_root).resolve()
    storage = KBStorage(kb_root)

    if args.source:
        sources = [Path(args.source)]
    else:
        sources_dir = kb_root / "00_sources"
        sources = [p for p in sources_dir.iterdir() if (p / "source.md").exists()]

    results = [build_from_source(src, kb_root, storage) for src in sources]
    print(json.dumps({"built": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
