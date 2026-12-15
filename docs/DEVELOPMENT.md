# 开发指南

[English](DEVELOPMENT.en.md)

## 开发环境与工作区模式

支持的宿主环境为 Windows 11 x64，需准备 PowerShell 7、Python 3.11+、Git，以及用于原生草稿校验的剪映专业版。

套件支持两种工作区用法：

- **开发态（同仓工作区）**：在开发仓库根完成 `scripts/setup.ps1` 后，直接以仓库根作为 `$workspace` 调试源码与 `skills/*/SKILL.md`；也可以通过 `-RuntimeRoot` 复用已有部署区的 `.local/runtime`。
- **部署态（隔离工作区）**：使用 `scripts/deploy.py --workspace $deploy stage --ref <提交>` 导出固定快照到独立目录（如 `$HOME\jianying-editing-suite`），通过 `deployment.json` 的 `source` 定位脚本，使运行数据与开发源码隔离。

需要调试 Agent Plan 视频分析、旁白合成或语音识别时，在目标工作区的 `.local/runtime/.env` 配置凭据。

## 测试与校验矩阵

### 1. 顶层回归与发行包自检

在仓库根目录执行：

```powershell
# 全量顶层单元测试
python -B -m unittest discover -s tests -v

# 发行源码包构建与上游哈希校验（目标须为新建或空目录）
python -B scripts/release.py out
```

`scripts/release.py` 会校验 `PUBLIC` 公开文件集、核对上游 `skill-manifest.json` 全部文件哈希、生成版本化源码 ZIP 与 `SHA256SUMS.txt`，并回读 ZIP 验证全部成员字节一致。

### 2. 分模块定向测试

```powershell
python -B -m unittest discover -s tests -p test_handoff.py -v
python -B -m unittest discover -s tests -p test_analysis.py -v
python -B -m unittest discover -s tests -p test_deploy.py -v
```

### 3. 上游运行时回归与主机原生验收

- 上游锁定运行时的完整测试套件位于 `third-party/jianying-draft-collab/skills/jianying-draft-collab/assets/runtime/scripts/`，使用已安装的运行时 Python 与 FFmpeg 路径运行，详见同级 `使用说明.md`。
- 更换机器或升级剪映专业版后，运行 `doctor`、原生 `probe --required read create` 与合成 `acceptance` 验证本机支持范围，并将实测结果更新至 [VERIFICATION.md](../VERIFICATION.md)。

## 主命令接口速查

统一通过 `scripts/run.ps1` 调用，自动绑定目标工作区的运行时与环境变量：

```powershell
$workspace = (Get-Location).Path
$run = Join-Path $workspace 'scripts/run.ps1'
$project = Join-Path $workspace 'private/jobs/sample-edit'

& $run -Workspace $workspace -SuiteArgs @('doctor')
& $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
& $run -Workspace $workspace -SuiteArgs @('analyze', $project)
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

`src/suite.py` 暴露的全部子命令包括：`doctor`、`prepare`、`analyze`、`build`（支持 `--handoff-zip`）、`pack`、`restore`、`import-draft`、`record-ui` 与 `acceptance`（支持 `--cloud`）。使用 `-Tool <video|voice|music|draft|env>` 可直接调用对应专项运行时工具。

## 变更工作流

1. 在 `dev` 分支基于最新提交开展修改，先阅读 [AGENTS.md](../AGENTS.md)、相关 `skills/*/SKILL.md` 及对应源码。
2. 单元测试与公开示例使用合成或可再分发素材，本地调试项目与中间文件统一放在 `private/jobs/`。
3. 变更命令参数、交付目录或技能行为时，同步更新 `skills/*/SKILL.md`、顶层文档与对应单元测试。
4. 增删公开源码或文档文件时，同步检查 `scripts/deploy.py` 的 `PUBLIC_PATHS` 与 `scripts/release.py` 的 `PUBLIC`。
5. 修改 `third-party/` 受管运行时文件时，同步更新 `runtime-manifest.json`、`skill-manifest.json` 中的 SHA-256 与字节数，补充 `THIRD_PARTY.md` 说明并运行运行时回归测试。
6. 运行定向单测、全量顶层单测与 `scripts/release.py <空目录>` 校验（验证结束后清理临时输出目录）。

## CI 与分支晋级

仓库配置了 `.github/workflows/windows.yml`，在 `windows-2025` runner 上对 `dev`、`test`、`main` 的推送以及面向 `test`、`main` 的 PR（含从草稿转为 Ready for Review）自动执行顶层单元测试与 `scripts/release.py out`。

标准晋级路径：

1. 将验证通过的改动推送至 `dev`。
2. 创建 `dev -> test` 的 PR，等待 Windows CI 通过后合并。
3. 创建 `test -> main` 的 PR，确认该提交对应的 Windows CI 通过后合并。
4. 同步本地 `dev`、`test`、`main` 三分支与远端一致。

## 正式发布与 SHA-256 双向核验

1. 在 `dev` 阶段更新 `scripts/release.py` 中的 `VERSION` 与 [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md) / [VERIFICATION.md](../VERIFICATION.md)，经完整 PR 晋级合入 `main`。
2. 在 `main` 对应提交上创建附注标签 `vMAJOR.MINOR.PATCH` 并推送至远端。
3. 在空输出目录执行 `python -B scripts/release.py <空目录>`，得到 `jianying-editing-suite-v<VERSION>-source.zip` 与 `SHA256SUMS.txt`。
4. 创建对应版本的 GitHub Release 并上传上述两项资产，在发布说明中记录提交哈希、CI 链接、验证摘要与已知范围。
5. 从 GitHub Release 重新下载已发布的源码 ZIP 与 `SHA256SUMS.txt`，在本地计算下载文件的 SHA-256 并确认逐字节一致。
