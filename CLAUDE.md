# ratel-bannerImg-skill

## 项目说明
帮助设计师和运营人员生成海报的 Claude Skill。

## 角色分工
- PM：Claude（本会话）
- 记事员：独立 Codex worker，每个开发节点结束后由 PM 打包 diff + 决策上下文发给它，写入 TUTORIAL.md
- 用户：只下发任务要结果

## 重要文件
- `PRD.md`：产品需求文档（v1.0 已冻结）
- `TUTORIAL.md`：Skill 制作教程，面向学生，实时更新
- `SKILL.md`：Skill 主文件（待创建）
- `assets/`：风格参考图等静态资源
- `references/`：外部参考资料
- `docs/`：其他文档

## 工程规范
- 所有提交用中文写 commit message，末尾加 Co-Authored-By 行
- v1 完成后通知用户建 GitHub 仓库
- Codex worker 负责教程记录，不用 Claude Code
