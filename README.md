# 剪映全链路剪辑 Skills

在 Windows 11 x64 上，把素材和剪辑要求交给 Codex，生成可编辑剪映草稿、预览和按时间码编写的精调交接单。已有草稿可封装为包含素材的 ZIP，在新的路径恢复后继续编辑。

## 安装

准备本机剪映专业版。在 Codex 打开本目录，使用 [INSTALL_PROMPT.md](INSTALL_PROMPT.md)，或执行 `pwsh -NoProfile -File scripts/setup.ps1`。安装器在项目内放置固定版本运行时。持有上游锁定下载物和包缓存时，可用 `-Offline -ArchiveCache <目录>`。剪映安装在自定义位置时，可向安装和运行脚本传入 `-App <剪映安装目录>`。

首次安装后，校验当前剪映版本并运行一次合成验收。以下命令的输出目录需为新目录。

```powershell
& .\.local\runtime\run.ps1 draft probe --required read create --output .local/native-check
& .\scripts\run.ps1 -SuiteArgs @('acceptance', '.local/acceptance')
```

自定义安装还可在 `draft probe` 命令中传入 `--app <剪映安装目录>`。更换剪映版本后按 `doctor` 的诊断运行针对新版本的探测。

## 工作流

1. 用 `$jianying-editing-suite` 提供素材目录、目标时长、用途和希望人工精调的位置。
2. 在同一工作项目运行 `prepare` 获取解码检查与关键帧，按任务运行 `analyze` 获取 Agent Plan 的转写和视觉证据。技能据此整理镜头顺序、字幕和旁白词。
3. 按 [合成剪辑计划](examples/production-plan.json) 编制 `production-plan.json`，并将 [视觉素材清单示例](examples/visual-assets.json) 按实际来源填写到同一项目目录。交给 `build` 生成草稿、预览、精调交接单和草稿 ZIP。
4. 执行 `restore <ZIP> --name <名称> --register` 将验证后的副本登记到剪映首页。登记期间先保存并退出剪映，重开后从「本地草稿」打开。在编辑器中完成最后的精调与导出。

PowerShell 入口接受参数数组，例如 `& .\scripts\run.ps1 -SuiteArgs @('restore', '样例.zip', '--name', '样例草稿', '--register')`。用 `doctor` 查看本地工具和剪映能力，用 `pack <草稿目录> <新ZIP>` 封装可解码的本地草稿，用 `restore` 的 `--projects <目录>` 指定恢复根。不加 `--register` 时可在指定的私人目录检验副本。

Agent Plan 专属密钥从 `VOLC_AGENT_API_KEY` 或 `ARK_API_KEY` 读取。后者作为回退，实际可用性由账户和服务响应决定。调用云端配音或素材分析时会向 Agent Plan 提交相关内容。用合成数据验收前，可先运行 `doctor` 确认本地能力。

支持范围以 [验收记录](VERIFICATION.md) 为准。普通视频、音频与文本轨使用本地素材。带未识别轨道、缺失素材或外部引用的草稿会给出诊断。草稿 ZIP 是本套件的恢复格式。剪映专业版 11.9.3.14945 在编辑器保存后生成的草稿，当前编解码器可能无法读取，封装时将给出待处理的文件名。

依据 [ClipSignal](https://github.com/yuxuan6426/clipsignal) 和 [剪映草稿协作](https://github.com/yuxuan6426/jianying-draft-collab) 的剪辑工作流。许可与分发边界见 [THIRD_PARTY.md](THIRD_PARTY.md)。
