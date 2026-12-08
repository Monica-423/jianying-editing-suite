---
name: jianying-editing-suite
description: "统筹从原始素材到编号素材包和剪映首页草稿的整片剪辑流程，涵盖素材准备、视频与原声理解、配音字幕、配乐混音和草稿交付。"
---

# 剪映全链路剪辑

从本技能目录的上两级定位源码根，按 [README](../../README.md) 选择 `scripts/run.ps1` 与目标工作区。项目数据存放在工作区的 `private/jobs/<任务名>/`，成品回传到原始输入目录下的 `剪映交付/<任务名>/`。开工前与用户确认素材位置、目标时长、受众、字幕和精调要求；首次部署或更换剪映版本后先完成原生探测与合成验收。

1. 调用 [素材准备](../jianying-media-prepare/SKILL.md) 复制源素材、校验哈希并生成时码和采样帧；随后调用 [素材分析](../jianying-media-analysis/SKILL.md)，由套件经 Agent Plan 独立完成原片时间码画面动作理解与原声转写，基于输出的结构化镜头证据编写 `production-plan.json`。
2. 编排镜头、旁白与字幕，按需结合 [配音字幕](../jianying-voice-captions/SKILL.md)、[配乐混音](../jianying-music/SKILL.md) 和 [视觉素材](../jianying-visual-assets/SKILL.md) 完成音画核验。
3. 调用 [草稿构建](../jianying-draft-build/SKILL.md) 生成编号素材包与可编辑草稿，回传至原始素材目录并在剪映退出后登记首页；预览视频、精调交接清单与中间产物保留在工作区。需要跨设备交付时在构建命令追加 `--handoff-zip`；导入交接 ZIP 使用 [草稿导入](../jianying-draft-import/SKILL.md)，封装已有草稿使用 [草稿迁移](../jianying-draft-transfer/SKILL.md)。
