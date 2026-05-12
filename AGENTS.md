# Buzi 项目规则

本项目是 buzi agent 及其 skill 的开发工作目录，使用 opencode agent + skill 方式构建教师个人知识库系统。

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
