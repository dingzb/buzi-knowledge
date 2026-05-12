---
name: buzi-kb-builder
description: 将 00_sources 中的 Markdown 资料拆解为 20_knowledge 中的轻量知识条目，并记录到 buzi.db
---

# Buzi KB Builder Skill

这个 skill 负责把已解析的 source.md 转化为初步知识库结构。

## 执行方式

```bash
python .opencode/skills/buzi-kb-builder/scripts/build_kb.py --kb-root knowledge-base
```

也可以只处理某个 source 目录：

```bash
python .opencode/skills/buzi-kb-builder/scripts/build_kb.py --source knowledge-base/00_sources/<slug> --kb-root knowledge-base
```

## v0.1 策略

前期不追求复杂知识图谱，先保证可运行：

- 从标题中抽取粗粒度知识条目
- 写入 `20_knowledge/uncategorized/<source-slug>/`
- 保留来源引用
- 为后续 LLM 精细抽取留出结构
- 每个知识条目写入 `buzi.db`

## 输出结构

```text
knowledge-base/20_knowledge/uncategorized/<source-slug>/
  overview.md
  topics/<topic>.md
```

## 注意

如果无法确认学科、年级、知识点，不要强行分类，先放到 `uncategorized`。
