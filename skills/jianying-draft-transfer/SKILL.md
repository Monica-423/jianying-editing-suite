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

核对素材哈希、目标路径和原生读回。遇到已保存草稿的格式无法解码时，保留原稿并报告文件名和 [验收记录](../../VERIFICATION.md) 中的已知限制。用户要求登记时，在剪映已保存并退出后，将恢复目标指向实际草稿根并加入 `--register`。整片项目需同时传 `--project <项目目录>`，套件会写入 `engineering/registration.json` 和 `state.json`。确认首页卡片和应用内播放后，可在剪映运行期间调用 `record-ui <项目目录> --homepage-card visible --playback passed` 更新观察结果。套件会保留同一草稿的已核验结果；保存重开和导出另行记录。
