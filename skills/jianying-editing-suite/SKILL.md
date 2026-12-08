---
name: jianying-editing-suite
description: "统筹从素材到剪映首页草稿的整片流程，包括视频理解、剪辑计划、编号素材包和草稿交付。用于跨多个环节的剪辑任务。"
---

# 剪映全链路剪辑

从本技能目录的上两级定位源码根。按 [README](../../README.md) 选择 `scripts/run.ps1` 和套件工作区。项目目录使用 `private/jobs/<任务名>/`，交付位置使用用户最初指定的素材目录。开工时确认素材、目标时长、受众、字幕和精调要求。首次部署或剪映版本变化时先做原生探测与合成验收。

1. 用 [素材准备](../jianying-media-prepare/SKILL.md) 核对素材并生成时码和采样帧。随后调用 [素材分析](../jianying-media-analysis/SKILL.md)，由套件通过 Agent Plan 理解视频和原声，再按输出的原片时间码、动作顺序与镜头证据编排剪辑。该步骤不依赖 harness 自身具备视觉能力。
2. 编排镜头、旁白和字幕，必要时参考 [配音字幕](../jianying-voice-captions/SKILL.md) 和 [配乐混音](../jianying-music/SKILL.md)。按 [视觉素材](../jianying-visual-assets/SKILL.md) 核对实际画面来源。
3. 用 [草稿构建](../jianying-draft-build/SKILL.md) 交付编号素材包和草稿，并登记到剪映首页。预览、精调清单和中间文件留在套件工作区。用户明确要交接 ZIP 时才追加 `--handoff-zip`。收到交接 ZIP 时用 [草稿导入](../jianying-draft-import/SKILL.md)。需要封装已有草稿时用 [草稿迁移](../jianying-draft-transfer/SKILL.md)。
