---
name: jianying-editing-suite
description: "统筹从素材到成片的剪映项目，包括取材、剪辑计划、可编辑草稿、预览和人工精调交接。用于用户要求跨多个环节完成整片制作时。"
---

# 剪映全链路剪辑

从本技能目录的上两级定位源码根。按 [README](../../README.md) 定位 `scripts/run.ps1` 和所选工作区，开工时确认素材、目标时长、受众、字幕和人工精调要求。将项目目录创建在工作区 `private/jobs/<任务名>/`，以便源视频副本、缓存和处理中间文件都留在技能套件工作区。构建完成后只将有效交付复制到用户输入素材目录。默认不交付草稿交接 ZIP，用户提出迁移需求时才生成，并使用 [草稿导入](../jianying-draft-import/SKILL.md) 登记到剪映首页。用 `doctor` 检查能力。首次部署或剪映版本变化时先执行相应的原生探测与合成验收。

1. 用 [素材准备](../jianying-media-prepare/SKILL.md) 核对素材并生成时码和采样帧。随后调用 [素材分析](../jianying-media-analysis/SKILL.md)，由套件通过 Agent Plan 理解视频和原声，再按输出的原片时间码、动作顺序与镜头证据编排剪辑。该步骤不依赖 harness 自身具备视觉能力。
2. 编排镜头、旁白和字幕，必要时参考 [配音字幕](../jianying-voice-captions/SKILL.md) 和 [配乐混音](../jianying-music/SKILL.md)。按 [视觉素材](../jianying-visual-assets/SKILL.md) 核对实际画面来源。
3. 用 [草稿构建](../jianying-draft-build/SKILL.md) 交付可编辑草稿、完整预览和按时间码的精调交接。竖屏和横屏尺寸按剪辑计划贯穿预览和原生草稿。需要登记时，用 `restore --register --project <项目目录>` 保存草稿索引回执，再用 `record-ui <项目目录> --homepage-card visible --playback passed` 记录实际观察到的剪映首页和播放结果。若任务包含已有草稿再封装或迁移，用 [草稿迁移](../jianying-draft-transfer/SKILL.md) 保全原稿，再验证隔离副本。
