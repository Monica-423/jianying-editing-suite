---
name: jianying-draft-import
description: "将剪映草稿交接 ZIP 校验、恢复并登记到剪映首页。用于导入已有草稿包或套件生成的交接包。"
---

# 剪映草稿导入

将交接 ZIP 安装为剪映首页可见的本机草稿。不要直接解压 ZIP。先从本技能目录的上两级定位源码根，按 [README](../../README.md) 选择运行时和本机剪映草稿根目录。运行前保存剪映正在编辑的草稿并退出剪映。

```powershell
& $run -Workspace $workspace -SuiteArgs @(
    'restore', $handoffZip, '--projects', $jianyingProjects,
    '--name', $draftName, '--register'
)
```

需要在整片项目中记录导入回执时增加 `--project $project`。恢复程序会检查包内容、重连素材、校验原生草稿并登记剪映索引。打开剪映后，确认首页卡片和草稿播放，再记录实际观察结果。

```powershell
& $run -Workspace $workspace -SuiteArgs @(
    'restore', $handoffZip, '--projects', $jianyingProjects,
    '--name', $draftName, '--register', '--project', $project,
    '--homepage-card', 'visible', '--playback', 'passed'
)
```

`剪映导入包` 是按 `001-音频`、`002-视频`、`003-图像`、`004-字幕` 排列的素材目录，应在剪映导入素材时按名称顺序添加。它与用于迁移草稿的交接 ZIP 是两种不同交付物。
