---
name: jianying-media-prepare
description: "在 Windows 本地对剪映项目的原始视频做解码检查、计算素材哈希、提取帧时码和关键采样帧。用于独立取材和剪辑前整理。"
---

# 剪映素材准备

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用该版本的 `scripts/run.ps1` 和所选工作区。

```powershell
& $run -Workspace $workspace -SuiteArgs @('prepare', $newProject, $video1, $video2)
```

将用户指定的视频按预期顺序传入，项目目录须为工作区 `private/jobs/` 下的新目录。安装后首次使用前按 README 验收本地能力。准备过程中会将素材复制到项目 `sources/`，校验副本哈希，并生成 `sources.json`、`state.json` 和 `engineering/` 下的采样帧及时间戳。`sources.json` 同时保留原输入路径和工作区副本路径。后续处理只读工作副本，用户原素材保持不变。
