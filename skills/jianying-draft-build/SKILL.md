---
name: jianying-draft-build
description: "从已准备素材和剪辑计划构建编号剪映素材包和首页可编辑草稿。适用于自动装配、继续构建和按需交接草稿。"
---

# 剪映草稿构建

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。参考 [剪辑计划示例](../../examples/production-plan.json) 和 [来源清单示例](../../examples/visual-assets.json)。在已准备的项目中核对素材哈希、镜头范围、帧数、旁白、字幕和配乐选择。构建可能请求 Agent Plan 合成语音或识别字幕，先按任务授权和运行时配置确认实际调用范围。

```powershell
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

构建会校验帧数、目标时长、画布和草稿名，并汇总超出镜头时隙的配音句子。出现 `needs_music_plan`、`needs_caption_review` 或 `needs_image_audit` 时，处理报告指出的输入，再以同一命令继续。

成功后核对返回的用户交付目录和首页登记结果。原始输入目录的 `剪映交付/<任务名>/` 包含 `剪映导入包/` 和可编辑的 `剪映草稿/`。素材分类和镜头文件按数字前缀排序，预览与精调清单留在工作区。剪映若还在运行，保存并退出后重跑原命令完成登记。重新打开剪映确认首页卡片和播放，按观察结果运行 `record-ui`。

用户明确要交接 ZIP 时，追加 `--handoff-zip`，也可以在首次交付后追加。跨设备从 ZIP 安装草稿时，使用 [草稿导入](../jianying-draft-import/SKILL.md)。
