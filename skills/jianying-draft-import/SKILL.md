---
name: jianying-draft-import
description: "将剪映草稿交接 ZIP 校验、重连素材并登记到剪映首页。用于导入套件封装的便携草稿。"
---

# 剪映草稿导入

收到套件生成的草稿交接 ZIP 时，直接把 ZIP 交给导入命令。从本技能目录的上两级定位源码根，按 [README](../../README.md) 选择运行时。先保存剪映正在编辑的草稿并退出剪映。

```powershell
& $run -Workspace $workspace -SuiteArgs @('import-draft', $handoffZip, '--name', $draftName)
```

套件校验包清单和素材哈希，将素材重新连接到本机路径，通过原生读回后写入当前剪映草稿索引。遇到同名草稿时，为新草稿换一个名称。需要把登记回执存入已有套件项目时，追加 `--project $project`。

打开剪映检查首页卡片和播放。关联了套件项目时，用 `record-ui` 记录实际观察结果。

`剪映导入包/` 内的编号素材可通过剪映的素材导入界面按名称排序添加。
