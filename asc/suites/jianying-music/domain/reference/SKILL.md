---
name: jianying-music
description: "为剪映项目渲染原创乐谱配乐或混入授权音频，输出旁白避让混音、分轨 WAV 与响度回执。"
---

# 剪映配乐与混音

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区，并按 [配乐参考](../../third-party/jianying-draft-collab/skills/jianying-draft-collab/references/bgm.md) 准备 48 kHz 旁白 WAV、带时间戳的字幕或提示列表及音乐来源。

```powershell
& $run -Workspace $workspace -Tool music -SuiteArgs @(
    'create', '--dialogue', $voice, '--cues', $cues, '--score', $score, '--output', $newOutput
)
```

按项目需要三选一指定音乐来源：`--score`（原创音符谱面，格式见已安装音乐引擎的 `references/schema.md`）、`--file`（已授权的等长音频）或 `--no-music`。完成后核对旁白原件、混音总时长、旁白区间避让与响度回执，将 `dialogue.wav` 与 `bgm.wav` 分轨交接给剪辑环节，`mix.wav` 作为成片试听预览。
