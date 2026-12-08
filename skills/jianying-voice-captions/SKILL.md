---
name: jianying-voice-captions
description: "为剪映项目组装或合成旁白、对齐词级时间戳并输出分轨/总轨 WAV 与 SRT 字幕。"
---

# 剪映配音与字幕

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区，并参照 [配音字幕参考](../../third-party/jianying-draft-collab/skills/jianying-draft-collab/references/audio.md) 编写段落清单与对齐参数。

```powershell
& $run -Workspace $workspace -Tool voice -SuiteArgs @('assemble', $manifest, $newOutput)
& $run -Workspace $workspace -Tool voice -SuiteArgs @('align', $placement)
```

根据音频来源选择对应动作：

- **已有旁白录音**：使用 `assemble`，清单内各段 `audio` 路径相对清单所在目录解析；已有词级时间戳时直接执行 `align`。
- **云端旁白合成**：将第一条命令动作改为 `synthesize`，经 Agent Plan 合成旁白。
- **云端语音识别**：需要对 `placement.json` 补齐识别时间戳时执行 `asr`。

交付前核对字幕时码、告警信息、听审效果与单行断句，输出分轨或总轨 WAV 及 SRT，并向剪辑环节说明音轨采用方式。
