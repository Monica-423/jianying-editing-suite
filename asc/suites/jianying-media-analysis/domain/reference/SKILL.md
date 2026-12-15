---
name: jianying-media-analysis
description: "通过套件调用 Agent Plan 理解已准备视频的原片时间码画面动作、转写原声并输出可溯源的剪辑证据。"
---

# 剪映素材分析

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。本步骤以 `prepare` 生成的 `sources.json` 作为输入。

```powershell
& $run -Workspace $workspace -SuiteArgs @('analyze', $project)
```

套件读取运行时 `.env` 中的 `VOLC_AGENT_API_KEY` 与 `VIDEO_MODEL`（未单独设置时沿用 `VISION_MODEL`），按 30 秒原片时间窗分段转码并优先通过视频输入分析场景、动作顺序、镜头运动与建议出入点。当目标模型仅支持图像输入时，套件自动对剩余时间窗抽取带原片时间码的关键帧并经 Agent Plan 视觉接口继续分析，已完成的视频窗口结果完整保留。

完成后核对 `engineering/analysis/analysis.json` 中的媒体 SHA-256、`video_understanding.mode`、每段原片时间范围、结构化场景解析状态与 ASR 词级偏移（时序帧模式下同步列出帧路径与时间码）。若因网络或鉴权中断而在 `engineering/analysis/` 留下 `.pending` 标记文件，先对照服务端回执核实该次请求状态后再继续执行。
