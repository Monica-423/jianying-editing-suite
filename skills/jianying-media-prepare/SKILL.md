---
name: jianying-media-prepare
description: "在 Windows 本地对剪映项目的原始视频做解码检查、计算素材哈希、提取帧时码和关键采样帧。用于独立取材和剪辑前整理。"
---

# 剪映素材准备

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用该版本的 `scripts/run.ps1` 和所选工作区。

```powershell
& $run -Workspace $workspace -SuiteArgs @('prepare', $newProject, $video1, $video2)
```

将用户指定的视频按预期顺序传入，项目目录须为新目录。安装后首次使用前按 README 验收本地能力。准备过程中会检查完整解码，生成 `sources.json`、`state.json` 和 `engineering/` 下的采样帧及时间戳。保留原始视频和原始路径，后续命令会按哈希核对。用原视频对应时码复核需要精确确认的动作和镜头切点。
