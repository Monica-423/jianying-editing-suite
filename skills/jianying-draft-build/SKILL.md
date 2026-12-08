---
name: jianying-draft-build
description: "从已准备素材和剪辑计划构建可编辑剪映草稿、完整预览、精调交接单和可迁移草稿包。适用于自动装配和继续同一项目的构建。"
---

# 剪映草稿构建

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。参考 [剪辑计划示例](../../examples/production-plan.json) 和 [来源清单示例](../../examples/visual-assets.json)。在已准备的项目中核对素材哈希、镜头范围、帧数、旁白、字幕和配乐选择。构建可能请求 Agent Plan 合成语音或识别字幕，先按任务授权和运行时配置确认实际调用范围。

```powershell
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

构建会先校验帧数与目标时长、画布尺寸和剪映安全草稿名。遇到配音超出镜头时隙时，它会汇总所有超时句子并停止，不截断语音。核对返回阶段和 `state.json`。出现 `needs_music_plan`、`needs_caption_review` 或 `needs_image_audit` 时，处理报告指出的输入再以同一命令继续，复用有效缓存。成功后检查 `delivery/` 下的 `剪映导入包`、本机草稿、预览和 `精调交接.md`。导入包目录按 `001-音频`、`002-视频`、`003-图像`、`004-字幕` 排序。默认将有效交付复制到首个输入素材目录下的 `剪映交付/<任务名>/`，缓存和处理文件留在工作区项目中。仅在用户明确需要草稿迁移包时运行 `build $project --handoff-zip`，并使用 [草稿导入](../jianying-draft-import/SKILL.md) 恢复并登记到剪映首页。
