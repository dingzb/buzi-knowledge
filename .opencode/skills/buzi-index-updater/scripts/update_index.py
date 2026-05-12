#!/usr/bin/env python3
"""Buzi v0.1 index updater.

Scans knowledge-base and updates JSON index files. Data is also available in buzi.db.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

_LIB = Path(__file__).resolve().parent.parent.parent / "lib"
sys.path.insert(0, str(_LIB))
from kb_storage import KBStorage  # noqa: E402


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kb-root", default="knowledge-base")
    args = parser.parse_args()

    kb_root = Path(args.kb_root).resolve()
    index_dir = kb_root / "index"
    index_dir.mkdir(parents=True, exist_ok=True)

    storage = KBStorage(kb_root)

    documents = []
    for meta_path in (kb_root / "00_sources").rglob("metadata.json"):
        meta = read_json(meta_path)
        documents.append({
            "title": meta.get("title", meta_path.parent.name),
            "slug": meta.get("slug", meta_path.parent.name),
            "original_path": meta.get("original_path", meta.get("source_file", "")),
            "source_dir": str(meta_path.parent),
            "source_md": str(meta_path.parent / "source.md"),
            "parsed_at": meta.get("parsed_at", ""),
            "sha256": meta.get("sha256", ""),
        })

    knowledge = []
    for md_path in (kb_root / "20_knowledge").rglob("*.md"):
        if md_path.name.startswith("."):
            continue
        title = md_path.stem
        first = md_path.read_text(encoding="utf-8", errors="replace").splitlines()[:5]
        for line in first:
            if line.startswith("# "):
                title = line[2:].strip()
                break
        knowledge.append({
            "title": title,
            "path": str(md_path),
            "category": "/".join(md_path.relative_to(kb_root / "20_knowledge").parts[:-1]),
        })

    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    relations = {
        "version": "buzi-v0.1",
        "updated_at": now,
        "note": "v0.1 uses file-level relations only; semantic relations can be added later.",
        "document_count": len(documents),
        "knowledge_count": len(knowledge),
        "db_sources": len(storage.get_sources()),
        "db_knowledge": len(storage.get_knowledge()),
        "db_generations": len(storage.get_generations()),
    }

    (index_dir / "documents.json").write_text(
        json.dumps(documents, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (index_dir / "knowledge.json").write_text(
        json.dumps(knowledge, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (index_dir / "relations.json").write_text(
        json.dumps(relations, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    report = f"""# Buzi 知识库构建报告

## 更新时间

{now}

## 统计

- 原始资料：{len(documents)}
- 知识条目：{len(knowledge)}
- SQLite 记录：{relations['db_sources']} 源 / {relations['db_knowledge']} 知识 / {relations['db_generations']} 生成

## 说明

当前为 v0.1 轻量索引，只扫描 Markdown 和 metadata。
另有 `buzi.db` 记录完整操作历史。后续可扩展：

- 向量索引
- 全文检索
- 学科/年级/知识点自动归类
- 知识关系图谱
"""
    (index_dir / "build-report.md").write_text(report, encoding="utf-8")
    print(json.dumps(relations, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
