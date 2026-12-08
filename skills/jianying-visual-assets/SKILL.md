---
name: jianying-visual-assets
description: "准备并审核讲解图页、封面与证据截图的来源清单，校验原图 SHA-256 哈希、画面覆盖与剪辑计划引用。"
---

# 剪映视觉素材

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区，参考 [来源清单示例](../../examples/visual-assets.json) 与 [图页参考](../../third-party/jianying-draft-collab/skills/jianying-draft-collab/references/image-generation.md)。

保留实拍图、截图或下载原图；采用 Chrome ChatGPT 生成新增讲解图页时，同步在来源清单中记录提示词、会话信息与下载原图哈希。确认画面事实、文字清晰度与可读性后，在 `production-plan.json` 的 `visual_asset_manifest` 字段指向清单文件，并以项目相对路径标注来源与对应片段。

```powershell
& $run -Workspace $workspace -Tool video -SuiteArgs @('audit-images', '--project', $project)
```

派生动画视频仍在编码阶段时，可先传 `--images-only` 完成静图与覆盖核验；编码完成后更新视频哈希并执行完整 `audit-images` 审核。
