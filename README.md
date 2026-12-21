# AG 的 Agent Skills

每个技能独立存放在 `skills/<技能名>/`，遵循 [Agent Skills 规范](https://agentskills.io/specification)。

## 添加技能

例如，创建 `skills/release-notes/SKILL.md`，写入以下内容。

```markdown
---
name: release-notes
description: 当用户需要发布说明时，根据指定版本之间的 Git 提交整理面向用户的变更摘要。
---

按新增功能、问题修复和破坏性变更分组。省略空分组，为破坏性变更注明迁移步骤。
```

目录名与 `name` 必须一致。使用小写字母、数字和单连字符，首尾不能是连字符，最长 64 个字符。`description` 应说明用途和触发场景，最长 1024 个字符。

按需添加 `scripts/`、`references/`、`assets/` 和 Codex 界面配置 `agents/openai.yaml`。

## 校验

在 Python 虚拟环境中安装校验工具，替换下方示例路径后运行。

```sh
python3 -m pip install skills-ref==0.1.1
agentskills validate skills/release-notes
```

GitHub Actions 在推送和拉取请求时逐个检查技能目录。格式检查不验证技能的实际执行效果。

## 许可

[MIT](LICENSE) © AGAGAG666
