---
name: jianying-draft-transfer
description: "在保全原稿的前提下封装剪映草稿为便携 ZIP、在隔离目录跨路径恢复并按需登记到本机剪映首页。"
---

# 剪映草稿迁移

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。操作始终保持源草稿只读，在独立输出路径完成封装与恢复，完整保留原时间线与本地素材。

```powershell
& $run -Workspace $workspace -SuiteArgs @('pack', $sourceDraft, $newZip)
& $run -Workspace $workspace -SuiteArgs @('restore', $newZip, '--projects', $isolatedRoot, '--name', $draftName)
```

封装与恢复完成后核对素材 SHA-256、目标路径与原生桥接读回结果。若源草稿因剪映手工保存格式超出当前便携编解码器支持范围而报错，原稿保持原样，按报错文件名对照 [验收记录](../../VERIFICATION.md) 中的已知限制向用户说明。需要将已校验的交接 ZIP 登记到剪映首页时，使用 [草稿导入](../jianying-draft-import/SKILL.md)。
