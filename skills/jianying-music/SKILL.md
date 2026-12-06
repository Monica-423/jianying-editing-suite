---
name: jianying-music
description: "为剪映单独制作原创背景音乐或将已有授权配乐与旁白混音，输出 BGM、旁白、混音和响度回执。"
---

# 剪映配乐与混音

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。按 [配乐参考](../../third-party/jianying-draft-collab/skills/jianying-draft-collab/references/bgm.md) 准备 48 kHz 旁白 WAV、带时间的字幕或提示列表，以及音乐来源。

```powershell
& $run -Workspace $workspace -Tool music -SuiteArgs @(
    'create', '--dialogue', $voice, '--cues', $cues, '--score', $score, '--output', $newOutput
)
```

三选一使用 `--score`（原创谱面）、`--file`（已授权的等长音频）或 `--no-music`。谱面格式在已安装音乐引擎的 `references/schema.md`。核对旁白原件、混音长度、说话区间避让和混音回执。试听与技术检查分别记录。向编辑交接 `dialogue.wav` 和 `bgm.wav` 时，`mix.wav` 作为预览使用。
