# 工作区约定

项目技能索引见 `README.md`，整片流程见 `skills/jianying-editing-suite/SKILL.md`。通过 `scripts/run.ps1 -Workspace <目录>` 选择开发区或部署区。源视频副本和处理中间文件放在对应工作区的 `private/jobs/`，交付物回传到原始输入目录。先保全用户保存的草稿，再对隔离副本封装与恢复。

部署由 `scripts/deploy.py` 从指定 Git 提交生成固定源码快照。用户级技能入口挂载部署区；调试时在开发区直接读取同名技能源码。

执行 `python -B -m unittest discover -s tests -v` 复验打包和恢复。发布执行 `python -B scripts/release.py <空输出目录>`，核对 GitHub 实际下载包的 SHA-256。
