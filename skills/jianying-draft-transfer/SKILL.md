---
name: jianying-draft-transfer
description: "保全用户保存的剪映草稿、封装可解码项目、在异路径从 ZIP 恢复并按需登记到剪映本地草稿。"
---

# 剪映草稿迁移

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。先保全用户最后保存的草稿。用独立目标路径进行封装和恢复，保留原时间线与源素材。

```powershell
& $run -Workspace $workspace -SuiteArgs @('pack', $sourceDraft, $newZip)
& $run -Workspace $workspace -SuiteArgs @('restore', $newZip, '--projects', $isolatedRoot, '--name', $draftName)
```

核对素材哈希、目标路径和原生读回。遇到已保存草稿的格式无法解码时，保留原稿并报告文件名和 [验收记录](../../VERIFICATION.md) 中的已知限制。需要将交接 ZIP 登记到首页时，使用 [草稿导入](../jianying-draft-import/SKILL.md)。
