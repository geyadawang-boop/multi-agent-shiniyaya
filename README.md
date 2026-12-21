# multi-agent-shiniyaya

用于明确授权的多代理工程任务。主控负责分工、整合与验收。执行者只接收各自的任务范围和必要输入。

## 使用范围

- [只读审计、并行开发、跨 Skill 协作与项目交接](references/execution-routes.md)各有独立的执行条件。
- [任务计划](references/plan-creation-template.md)记录依赖、文件归属和验收方式。
- [验收协议](references/verification-protocol.md)区分单项完成、整合通过和未验证内容。

普通进度询问、单文件修改或概念讨论无需启用多代理。只有明确授权后才可委派。

## 安装与验证

将 `SKILL.md`、`agents/` 和 `references/` 保持原有结构，放入新的 `multi-agent-shiniyaya/` 技能目录。保留现有安装，先在独立目录验证候选。

仓库只包含运行所需文件和本说明。原来的静态校验器、路由语料和单元测试保存在仓库外。旧版校验器依赖其配套语料，直接对新版运行目录执行会缺少文件。静态路由验证只覆盖参考规则，实际触发和执行取决于宿主。
