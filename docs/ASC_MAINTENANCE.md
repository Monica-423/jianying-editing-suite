# ASC 2.0 开发与维护

[English](ASC_MAINTENANCE.en.md)

剪映产品仓库和 ASC 注册工作区承担不同职责。产品功能在本仓库的 `dev`、`test`、`main` 分支开发、验收和发布。已注册 ASC 套件的源码主权、注册信息及实际部署由 ASC 工作区维护。

ASC 注册表包含 9 个独立的 Jianying ASC 套件。每个套件保留自己的 ASC 入口、适配器、领域参考、验收项和修复指南。本仓库的 `asc/` 保存这些套件经提交并审计的固定版本源码快照，用于产品源码分发。产品安装流程继续安装现有的 9 个用户技能入口。

## 更新产品仓库中的 ASC 快照

先在已注册的 ASC 工作区分别完成套件修改、提交和审计，再从干净的工作区检出运行：

```powershell
python -B scripts/sync_asc_suites.py --workspace-root D:\EveOfRSI\workspace-showcase
```

同步程序要求注册表中的版本与每个套件的 `HEAD` 一致，且各套件工作树干净。它从这些提交导出受 Git 管理的文件，并更新 `asc/manifest.json`。审查快照与清单后，再按产品仓库的晋级流程提交。

## 产品仓库校验

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/release.py <空输出目录>
```

发行包构建器核对 `asc/manifest.json` 中九个完整 ASC 套件与各自版本。GitHub Pages 保持独立静态站点流程，修改文档不改变页面内容或样式。

## 注册和部署边界

产品发行包中的 ASC 快照用于源码分发，不会在 Agent 宿主注册或激活 ASC 套件。注册或升级实际 ASC 套件时，应在 ASC 工作区使用对应套件的工作流和入口。产品目录里的 `deployment.json` 与固定快照只管理剪映产品技能套件。
