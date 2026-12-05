# 工作区约定

项目技能见 `skills/jianying-editing-suite/SKILL.md`。Windows 运行时、用户素材、生成件和回执保存在 Git 忽略目录。通过 `scripts/run.ps1` 调用安装后的运行时。先保全用户保存的草稿，再对隔离副本封装与恢复。

执行 `python -B -m unittest discover -s tests -v` 复验打包和恢复。发布执行 `python -B scripts/release.py <空输出目录>`，核对 GitHub 实际下载包的 SHA-256。
