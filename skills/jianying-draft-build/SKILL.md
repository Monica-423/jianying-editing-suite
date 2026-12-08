---
name: jianying-draft-build
description: "从已准备素材和剪辑计划构建可编辑剪映草稿、完整预览、精调交接单和可迁移草稿包。适用于自动装配和继续同一项目的构建。"
---

# 剪映草稿构建

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。参考 [剪辑计划示例](../../examples/production-plan.json) 和 [来源清单示例](../../examples/visual-assets.json)。在已准备的项目中核对素材哈希、镜头范围、帧数、旁白、字幕和配乐选择。构建可能请求 Agent Plan 合成语音或识别字幕，先按任务授权和运行时配置确认实际调用范围。

```powershell
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

构建会先校验帧数与目标时长、画布尺寸和剪映安全草稿名。遇到配音超出镜头时隙时，它会汇总所有超时句子并停止，不截断语音。核对返回阶段和 `state.json`。出现 `needs_music_plan`、`needs_caption_review` 或 `needs_image_audit` 时，处理报告指出的输入再以同一命令继续，复用有效缓存。成功后检查 `delivery/` 下的草稿、预览、`精调交接.md` 和 `Jianying-draft.zip`。需要直接登记时，使用 [草稿迁移](../jianying-draft-transfer/SKILL.md) 并附上 `--project $project`；打开剪映核对首页卡片和播放后，用 `record-ui` 把观察结果写回项目。
