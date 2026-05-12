#!/usr/bin/env python3
"""Buzi v0.1 document parser.

Accepts an external file path, copies it into knowledge-base/00_sources with a
timestamp-based name to prevent collisions, converts to Markdown with markitdown,
and records metadata in SQLite (buzi.db).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterable

_LIB = Path(__file__).resolve().parent.parent.parent / "lib"
sys.path.insert(0, str(_LIB))
from kb_storage import KBStorage  # noqa: E402

SUPPORTED_EXTS = {
    ".pdf", ".ppt", ".pptx", ".doc", ".docx", ".xls", ".xlsx",
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".txt", ".md"
}


def _timestamp_slug() -> str:
    return datetime.now().strftime("%Y%m%dT%H%M%S")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_files(input_path: Path) -> Iterable[Path]:
    if input_path.is_file():
        yield input_path
        return
    for p in input_path.rglob("*"):
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS:
            yield p


def convert_to_markdown(path: Path) -> str:
    if path.suffix.lower() == ".md":
        return path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8", errors="replace")
        return f"# {path.stem}\n\n{text}"
    try:
        from markitdown import MarkItDown
    except Exception as exc:
        raise RuntimeError(
            "markitdown is not installed. Install it with: pip install 'markitdown[all]'"
        ) from exc
    md = MarkItDown()
    result = md.convert(str(path))
    return getattr(result, "text_content", str(result))


def rough_summary(markdown: str, max_chars: int = 1200) -> str:
    text = re.sub(r"\n{3,}", "\n\n", markdown).strip()
    return text[:max_chars] + ("..." if len(text) > max_chars else "")


def parse_one(source_path: Path, kb_root: Path, storage: KBStorage) -> dict:
    slug = _timestamp_slug()
    ext = source_path.suffix.lower()
    stored_name = slug + ext

    out_dir = kb_root / "00_sources" / slug
    original_dir = out_dir / "original"
    original_dir.mkdir(parents=True, exist_ok=True)

    copied = original_dir / stored_name
    if source_path.resolve() != copied.resolve():
        shutil.copy2(source_path, copied)

    markdown = convert_to_markdown(source_path)
    (out_dir / "source.md").write_text(markdown, encoding="utf-8")
    (out_dir / "summary.md").write_text(
        f"# {source_path.stem} 摘要\n\n{rough_summary(markdown)}\n",
        encoding="utf-8",
    )

    now = datetime.now()
    parsed_at = now.strftime("%Y-%m-%dT%H:%M:%S")
    file_hash = sha256(source_path)

    metadata = {
        "title": source_path.stem,
        "slug": slug,
        "original_path": str(source_path),
        "stored_name": stored_name,
        "extension": ext,
        "sha256": file_hash,
        "parse_engine": "markitdown",
        "parse_version": "buzi-v0.1",
        "parsed_at": parsed_at,
        "outputs": {
            "source_md": str(out_dir / "source.md"),
            "summary_md": str(out_dir / "summary.md"),
            "metadata_json": str(out_dir / "metadata.json"),
        },
    }
    (out_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    storage.insert_source(
        slug=slug,
        original_path=source_path,
        original_filename=source_path.name,
        stored_name=stored_name,
        extension=ext,
        sha256=file_hash,
        parsed_at=parsed_at,
        source_md_path=out_dir / "source.md",
    )

    return metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="External file or directory to parse (copied into 00_sources)")
    parser.add_argument("--kb-root", default="knowledge-base")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        raise SystemExit(f"Input not found: {input_path}")

    kb_root = Path(args.kb_root).resolve()
    kb_root.mkdir(parents=True, exist_ok=True)

    storage = KBStorage(kb_root)

    files = list(iter_files(input_path))
    if not files:
        raise SystemExit(f"No supported files found: {input_path}")

    results = [parse_one(p, kb_root, storage) for p in files]
    print(json.dumps({"parsed": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
