---
name: jianying-media-prepare
description: "在 Windows 本地对原始视频执行解码检查、计算 SHA-256 哈希并提取帧时码和关键采样帧，为后续分析与剪辑建立工作副本。"
---

# 剪映素材准备

从本技能目录的上两级定位源码根，按 [README](../../README.md) 调用该版本的 `scripts/run.ps1` 并传入所选工作区。

```powershell
$project = Join-Path $workspace "private/jobs/$jobName"
& $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
```

`$project` 指向工作区 `private/jobs/` 下的新建任务目录。传入素材文件夹时按文件名顺序读取支持的视频格式；需要自定义素材顺序时依次传入各视频路径。视频分散在多个目录时，默认以首个视频所在目录为交付回传目录，也可通过 `--input-directory` 显式指定原始输入目录。

套件将素材复制到项目的 `sources/`，校验工作副本哈希并执行完整解码，生成 `sources.json`、`state.json` 及 `engineering/` 下的采样帧与时间戳。`sources.json` 记录原始路径、回传目录和工作副本路径，后续分析与构建统一读取该工作副本。
