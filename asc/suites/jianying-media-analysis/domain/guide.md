# jianying-media-analysis

本套件保留的原始 Codex 技能说明位于 [reference/SKILL.md](reference/SKILL.md)。开始任务时先阅读该说明，再按其中的输入、操作和交付约定处理用户请求。

原技能附带的参考资料与脚本均保存在 reference/ 下。来源文件路径及 SHA-256 记录在 source-receipt.json 中。该回执用于核对迁移完整性。

ASC 任务输入是用户请求的文本载荷，处理阶段将其原样交给宿主代理。宿主代理依据上述技能说明执行具体领域工作。
