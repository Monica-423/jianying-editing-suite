---
name: jianying-visual-assets
description: "准备或审核剪映讲解图页、封面与证据截图的来源清单，核对原图哈希、素材覆盖和剪辑计划中的使用位置。"
---

# 剪映视觉素材

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。使用 [来源清单示例](../../examples/visual-assets.json) 和 [图页参考](../../third-party/jianying-draft-collab/skills/jianying-draft-collab/references/image-generation.md)。

保留实拍、截图或图页下载原件。项目使用新增讲解图页时按运行时支持的 Chrome ChatGPT 创建图片流程记录提示词、会话和下载原图哈希。逐项核对原图事实、文字与可读性，在 `production-plan.json` 指定 `visual_asset_manifest`，用项目相对路径记录来源和使用片段。

```powershell
& $run -Workspace $workspace -Tool video -SuiteArgs @('audit-images', '--project', $project)
```

派生视频仍在编码时，可用 `--images-only` 提前核验图像与覆盖。编码结束后更新视频哈希并运行完整审核。文件审核与网页会话中的实际生成证据分别记录。
