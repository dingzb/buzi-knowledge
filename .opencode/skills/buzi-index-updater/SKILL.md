---
name: buzi-index-updater
description: 扫描 knowledge-base 并更新 documents.json、knowledge.json、relations.json 和 build-report.md，同时引用 buzi.db 统计
---

# Buzi Index Updater Skill

这个 skill 负责维护轻量索引。

## 执行方式

```bash
python .opencode/skills/buzi-index-updater/scripts/update_index.py --kb-root knowledge-base
```

## 输出

```text
knowledge-base/index/documents.json
knowledge-base/index/knowledge.json
knowledge-base/index/relations.json
knowledge-base/index/build-report.md
```

## 说明

v0.1 索引以文件扫描为主，不做向量索引。
索引中同时引用 `buzi.db` 中的源/知识/生成数量统计。
后续可扩展 embedding、全文检索和知识图谱。
