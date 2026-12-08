---
name: jianying-draft-import
description: "校验草稿交接 ZIP 清单与素材哈希，重连本地媒体路径并通过原生读回后登记到剪映首页。"
---

# 剪映草稿导入

从本技能目录的上两级定位源码根，按 [README](../../README.md) 选择目标工作区与 `scripts/run.ps1`。执行导入前先保存正在编辑的工程并退出剪映专业版。

```powershell
& $run -Workspace $workspace -SuiteArgs @('import-draft', $handoffZip, '--name', $draftName)
```

套件会校验交接包清单与素材 SHA-256，将媒体路径重写为本机目录，完成原生桥接读回后写入剪映草稿索引。若目标草稿名已存在，改用新名称即可继续导入；需要把登记回执关联到已有套件项目时，追加 `--project $project`。

导入完成后打开剪映检查首页卡片与时间线播放；关联了套件项目时使用 `record-ui` 记录界面验收结果。配套的 `剪映导入包/` 可在剪映素材导入界面按数字前缀顺序添加。
