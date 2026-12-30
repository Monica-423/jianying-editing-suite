# jianying-editing-suite

[English](README.en.md) · [产品说明页](https://monica-423.github.io/jianying-editing-suite/) · [安装清单](INSTALL_PROMPT.md) · [仓库维护](AGENTS.md) · [验收记录](VERIFICATION.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-zh-dark.svg">
  <img src="docs/assets/cover-zh-light.svg" width="100%" alt="jianying-editing-suite · 剪映剪辑技能套件">
</picture>

## 把素材文件夹交给 AI 做初剪，打开剪映直接精调

剪片最费时间的往往不是最后几分钟的微调，而是把几十段素材看完、挑镜头、配旁白字幕、找不抢人声的背景音乐再逐轨摆进时间轴。`jianying-editing-suite` 面向 Windows 11 x64，把素材准备、看片与原声理解、旁白字幕、原创配乐、视觉素材核验、编号素材包交付、可编辑剪映草稿构建、首页登记及跨电脑交接包还原拆成 9 个可独立调用的技能，实测支持剪映专业版 `11.9.3.14945` 与 `12.1.0.15067`。

**先看产品说明与安装指引**：访问 [产品说明页](https://monica-423.github.io/jianying-editing-suite/) 查看四轨草稿结构与交付目录；本机冷启动安装、版本适配及实测回执见 [验收记录](VERIFICATION.md) 与 [开发记录](docs/DEVELOPMENT_LOG.md)。

<details><summary>展开一句话 AI Agent 接入提示词、日常调用与本机命令</summary>

### 首次接入与自检

> 请从 https://github.com/Monica-423/jianying-editing-suite 获取剪映剪辑技能套件，按 INSTALL_PROMPT.md 部署并挂载到当前 Agent。用合成素材验收，导入测试草稿并在剪映专业版首页确认可见、可打开、可播放。汇报各项结果和待配置项。

### 日常调用

> 使用 `jianying-editing-suite` 处理 `<素材文件夹>`，目标时长 `<时长>`，输出编号素材包与可编辑剪映草稿并登记到首页。

> 使用 `jianying-draft-import` 将 `<Jianying-draft.zip>` 校验并导入剪映首页，命名为 `<草稿名>`。

### 开发仓库部署命令（Windows PowerShell）

```powershell
$deploy = Join-Path $HOME 'jianying-editing-suite'
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw '部署源码准备失败' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw '运行时安装失败' }
$run = Join-Path $stage.source 'scripts/run.ps1'
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status
```

</details>

## 运行机制

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg">
  <img src="docs/assets/workflow-zh-light.svg" width="100%" alt="剪映剪辑技能套件从素材到首页草稿的四步流程">
</picture>

1. **隔离准备与画面理解**：`prepare` 在工作区 `private/jobs/<任务名>/` 建立只读素材副本与 SHA-256 清单，绝不改动原始目录；`analyze` 按原片时间码分析画面动作与语音内容（模型仅支持图像时自动抽帧回退）。
2. **旁白、字幕与避让配乐**：依据 `production-plan.json` 合成对齐旁白与单行字幕，并生成或混入随人声自动压低、停顿抬升的背景音乐。
3. **按版本指纹原生构建并读回**：根据本机剪映核心文件 SHA-256 自动绑定宿主（`11.9` 用 `vebun.exe`，`12.1.0.15067` 用 `bun.exe`），生成四轨草稿、独立预览视频并执行原生读回校验。
4. **目录回传与安全首页登记**：成品按 `001-音频`、`002-视频`、`003-图像`、`004-字幕` 回传至原始目录的 `剪映交付/<任务名>/`；登记本机 `root_meta_info.json` 前自动用字节级 `tasklist` 检查进程占用、备份原索引并在写入后逐条回读核验；追加 `--handoff-zip` 可生成跨电脑交接包。

## 9 项技能与核心目录

- **整片统筹与素材理解** · `jianying-editing-suite`（全流程总控）· `jianying-media-prepare`（副本、哈希与解码检查）· `jianying-media-analysis`（时间码画面动作与语音分析）
- **声音与画面制作** · `jianying-voice-captions`（旁白与单行字幕）· `jianying-music`（原创/授权配乐与人声避让）· `jianying-visual-assets`（封面与图页核验）
- **草稿交付与迁移** · `jianying-draft-build`（草稿装配与首页登记）· `jianying-draft-transfer`（便携交接包导出与异路径恢复）· `jianying-draft-import`（交接包校验导入首页）
- **核心入口文档** · [安装清单](INSTALL_PROMPT.md) · [Agent 双轨指南](docs/AI_AGENT_GUIDE.md) · [架构说明](docs/ARCHITECTURE.md) · [开发指南](docs/DEVELOPMENT.md) · [ASC 2.0 维护](docs/ASC_MAINTENANCE.md)
- **日常运行命令**（部署完成后）：
  ```powershell
  & $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
  & $run -Workspace $workspace -SuiteArgs @('analyze', $project)
  & $run -Workspace $workspace -SuiteArgs @('build', $project)
  ```
- **下游应用示例** · [yuanbao-cutaway](https://github.com/yuxuan6426/yuanbao-cutaway)（结合腾讯元宝 SearchPro 为口播视频自动找公共领域补画，并调用本套件输出剪映 12.1 草稿）。

## 运行范围与许可协议

- **运行环境**：面向 Windows 11 x64，实测兼容剪映专业版 `11.9.3.14945` 与 `12.1.0.15067`；云端画面理解、配音与转写需在 `.local/runtime/.env` 配置 `VOLC_AGENT_API_KEY`，离线剪辑、乐谱配乐与草稿迁移无需密钥。
- **登记提醒**：写入本机剪映首页索引前需先保存并退出剪映专业版；在剪映内手工保存过的草稿再次打包为便携 ZIP 时可能改变字幕样式，详见 [验收记录](VERIFICATION.md)。
- **分支流**：`dev` → `test`（PR + Windows CI）→ `main`（PR + Windows CI），正式版附带源码 ZIP 与 `SHA256SUMS.txt`。
- **ASC 2.0 细胞生态**：仓内 `asc/suites/` 9 套细胞快照遵循 **[生生 · Eve of RSI (ASC 2.0 v2.1)](https://github.com/yuxuan6426/eve-of-rsi)** 协议内核（支持 `asc.mjs ensure`、`asc.mjs compact` 与跨宿主壳层 Hook）。
- **来源与许可**：整合自 [ClipSignal](https://github.com/yuxuan6426/clipsignal) 与 [jianying-draft-collab](https://github.com/yuxuan6426/jianying-draft-collab)，详细许可与归属见 [LICENSE](LICENSE) 与 [THIRD_PARTY.md](THIRD_PARTY.md)。
