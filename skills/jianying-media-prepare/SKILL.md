---
name: jianying-media-prepare
description: "在 Windows 本地对剪映项目的原始视频做解码检查、计算素材哈希、提取帧时码和关键采样帧。用于独立取材和剪辑前整理。"
---

# 剪映素材准备

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用该版本的 `scripts/run.ps1` 和所选工作区。

```powershell
$project = Join-Path $workspace "private/jobs/$jobName"
& $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
```

项目目录须为套件工作区 `private/jobs/` 下的新目录。传入用户素材文件夹时，套件按文件名排序读取其中的视频。需要指定素材顺序时，依次传入文件路径。视频分散在多个目录时，默认回传到第一个视频所在目录，可用 `--input-directory` 指定用户原始输入目录。

套件把素材复制到项目的 `sources/`，校验副本哈希并解码，生成 `sources.json`、`state.json` 和 `engineering/` 下的采样帧及时间戳。`sources.json` 记录原始路径、回传目录和工作副本路径。后续分析和构建读取工作副本。
