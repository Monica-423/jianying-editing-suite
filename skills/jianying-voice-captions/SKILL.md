---
name: jianying-voice-captions
description: "为剪映单独生成或组装旁白、对齐字幕并交付 WAV 和 SRT。适用于已有录音、本地字幕对齐或经授权调用 Agent Plan 配音与识别。"
---

# 剪映配音与字幕

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。按 [配音字幕参考](../../third-party/jianying-draft-collab/skills/jianying-draft-collab/references/audio.md) 编写段落清单和对齐要求。

```powershell
& $run -Workspace $workspace -Tool voice -SuiteArgs @('assemble', $manifest, $newOutput)
& $run -Workspace $workspace -Tool voice -SuiteArgs @('align', $placement)
```

`assemble` 用已有音频，段落的 `audio` 路径相对清单。需要请求 Agent Plan 合成时，将第一条命令的动作改为 `synthesize`。只有需要云识别时才对 `placement.json` 执行 `asr`。手头有可用词级时间戳时先用 `align`。核对字幕时间、警告、人工听审和单行断句。交付分轨或总轨及 SRT，告诉剪辑方音频轨的采用方式。
