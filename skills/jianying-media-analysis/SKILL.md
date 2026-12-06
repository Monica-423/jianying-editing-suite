---
name: jianying-media-analysis
description: "用 Agent Plan 对已准备的剪映素材做语音转写和关键帧视觉分析，输出可追踪到原素材的剪辑证据。"
---

# 剪映素材分析

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。项目需要来自 `prepare` 的 `sources.json` 和采样帧。

```powershell
& $run -Workspace $workspace -SuiteArgs @('analyze', $project)
```

此命令会通过 Agent Plan 提交采样图像和分段音频，在任务已授权发送相关素材时运行。用 `engineering/analysis/analysis.json` 对照素材哈希、帧文件名和语音分段偏移。把 ASR 的片段内时间加上 `offset_seconds` 后定位原片，按实际画面复核主体、动作和剪辑窗口。遇到未决 ASR 请求记录时，核对该请求结果和现有回执后再决定是否重试。
