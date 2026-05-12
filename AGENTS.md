# Buzi 项目规则

本项目使用 opencode agent + skill 方式构建教师个人知识库。

## 目录约定

```text
knowledge-base/
  00_sources/        用户指定外部文件拷贝（时间戳命名防重名）
  10_assets/         图片、表格、图示等标准化资产
  20_knowledge/      学科/年级/知识点组织的可复用知识
  30_memory/         教师个人经验、偏好、风格、反馈
  40_generation/     已生成的教案、课件大纲、试题等
  index/             documents.json、knowledge.json、relations.json、build-report.md
  buzi.db            SQLite 数据库，记录源文件、知识、生成的时间等信息
```

## Agent 约束

- `buzi` 是主控 agent。
- 文档解析必须优先调用 `buzi-document-parser`。
- 知识库构建必须优先调用 `buzi-kb-builder`。
- 索引更新必须优先调用 `buzi-index-updater`。
- 文档生成必须优先调用 `buzi-doc-generator`。

## Skill 约束

每个 skill 应尽量自包含：

```text
.opencode/skills/<skill-name>/
  SKILL.md
  scripts/
```

共享模块放在 `.opencode/skills/lib/`。

不要优先在项目根目录创建临时工具脚本。
