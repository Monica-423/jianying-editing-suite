# 第三方来源与许可

- ClipSignal 发布基线 `80fe2b7579bac3a2e1fb061846de14df0a15a228`，Apache-2.0。 [原始仓库](https://github.com/yuxuan6426/clipsignal)
- 剪映草稿协作固定到 `d57594f4a214d18a603d9546d6c3a42a7f1b7b09`，MIT。复制其受管源码、安装脚本及许可声明。修复 Skill 许可摘要，增加延迟登记和进程级剪映路径选项，复用依赖安装阶段完整的环境检查，重算受影响清单。 [上游提交](https://github.com/yuxuan6426/jianying-draft-collab/tree/d57594f4a214d18a603d9546d6c3a42a7f1b7b09)
- 音乐和媒体运行构件按上游版本与摘要下载，保留 pyJianYingDraft、music-skill、采样音源、FluidSynth 和 FFmpeg 的各自声明。 [第三方声明](third-party/jianying-draft-collab/THIRD_PARTY_NOTICES.md)

使用者自行提供剪映专业版、系统字体以及素材授权。发布资产限公开源码与可分发合成素材。

本机部署修复：原生剪映桥接使用持久工作目录，避免 Windows 子进程锁住临时请求目录；同步 `jianying-draft-collab` 本地提交 `fe1c7c6`（2026-12-27），适配 Windows 剪映专业版 `12.1.0.15067`（`bun.exe` 宿主指纹绑定）、修复中文系统 `tasklist` 进程编码判定并加固 `root_meta_info.json` 首页登记回读校验。
