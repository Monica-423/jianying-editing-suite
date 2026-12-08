---
name: jianying-draft-build
description: "基于已准备素材与剪辑计划构建编号剪映导入包和可编辑草稿，回传原始输入目录并登记到剪映首页。"
---

# 剪映草稿构建

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区，参考 [剪辑计划示例](../../examples/production-plan.json) 与 [来源清单示例](../../examples/visual-assets.json)。构建前确认素材哈希、镜头区间、帧数、旁白、字幕与配乐配置就绪（涉及云端旁白或字幕识别时确认运行时 `.env` 已配置 Agent Plan 凭据）。

```powershell
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

构建过程自动校验帧数、目标时长、画布尺寸和草稿名，并汇总超出镜头时隙的配音句子。若报告返回 `needs_music_plan`、`needs_caption_review` 或 `needs_image_audit`，补齐对应输入后直接重跑同一 `build` 命令继续。

构建成功后，原始输入目录下的 `剪映交付/<任务名>/` 会获得按数字前缀排序的 `剪映导入包/` 与可编辑 `剪映草稿/`；完整预览与精调交接清单保存在工作区。剪映已退出时套件自动完成首页登记；若构建时剪映正在运行，保存退出后重跑原命令即可补齐登记。重新打开剪映确认首页卡片与播放效果后，执行 `record-ui` 写入界面验收结果。

需要跨设备传递草稿时，为 `build` 追加 `--handoff-zip` 生成 `Jianying-draft.zip`（可在首次交付后补加）；接收端通过 [草稿导入](../jianying-draft-import/SKILL.md) 登记到首页。
