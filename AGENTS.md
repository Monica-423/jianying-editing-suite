# 工作区约定

项目技能索引见 `README.md`，整片流程见 `skills/jianying-editing-suite/SKILL.md`。通过 `scripts/run.ps1 -Workspace <目录>` 选择开发区或部署区。源视频副本和处理中间文件放在对应工作区的 `private/jobs/`，交付物回传到原始输入目录。先保全用户保存的草稿，再对隔离副本封装与恢复。

部署由 `scripts/deploy.py` 从指定 Git 提交生成固定源码快照。用户级技能入口挂载部署区；调试时在开发区直接读取同名技能源码。

执行 `python -B -m unittest discover -s tests -v` 复验打包和恢复。发布执行 `python -B scripts/release.py <空输出目录>`，核对 GitHub 实际下载包的 SHA-256。

## 开发入口

- 新贡献者先读 [开发指南](docs/DEVELOPMENT.md) 和 [架构说明](docs/ARCHITECTURE.md)。Agent 接续任务时同时读 [Agent 指南](docs/AI_AGENT_GUIDE.md) 和 [开发记录](docs/DEVELOPMENT_LOG.md)。
- 上游锁定源码位于 `third-party/jianying-draft-collab/`。修改受管文件时，同时更新 `runtime-manifest.json`、`skill-manifest.json` 的摘要和字节数，并运行对应运行时测试。不要把本仓库的改动写进上游代码却遗漏来源说明。
- 公开样例和发行内容使用合成素材。`.env`、`.local/`、`private/`、`out/`、用户草稿、媒体、缓存和原始运行日志不进入 Git。
- 先在 `dev` 验证，再通过 PR 将候选版合入 `test`，验收后再合入 `main`。进入正式分支前运行 Windows CI，并保留提交对应的验收记录。
- 影响技能、部署包或第三方源码清单时，检查 `scripts/release.py` 的公开文件集合、发行 ZIP 内容和哈希。
