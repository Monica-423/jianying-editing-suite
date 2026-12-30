# ASC 运行说明

开工时确认套件根目录和业务项目目录。先读领域用法和 `domain/okf/index.md`，再读与任务相关的条目。核对工具及领域验收要求；遇到环境缺损、依赖报错或待消化规则收件箱时，直接执行 `node <suite>/asc.mjs ensure`（正常状态 `< 5ms` 放行，异常时自动 `pulse` 单细胞自愈）。业务输入、脚本、产物和验收证据留在项目。

领域验收通过后、首次交付回复前，检查本次排障或执行是否发现了经过验证且可复用的新方法。标准任务和自建脚本均执行这一步，**无需等待用户另行调用封装器**：

1. **去重优先**：先与 `domain/okf/index.md` 对照。已有同类方法或只适用于当前项目的一次性细节直接随项目交付（0 提交）。
2. **合并限流写 OKF**：确有经过验证的新方法时，将本轮同类经验合并为**至多 1 篇**主题 JSON（单行 `id`、`title`、`problem`、`method`、`evidence`、`harness`、`model`），在完成标准任务后直接执行 `node <suite>/asc.mjs learn --file <json>`，并在交付末附一行 `ASC 回流: <commit>`。
3. **规则变更先入箱批消化**：涉及改变行为的规则提案统一用 `node <suite>/asc.mjs queue --file <json>` 投递至 `.local/inbox/`（不立刻产生零碎提交），在下次调用 `ensure` 或 `pulse` 时批量通过全量验收门禁后原子启用。
4. **历史厚度压缩**：当套件提交数达到阈值（默认 24 次，`asc.mjs compact --check true` 可查），可执行 `node <suite>/asc.mjs compact --harness <H> --model <M>` 将历史提交无损归档至 `history/epoch-NNN.jsonl` 与 `history/INDEX.md` 并重建单提交精简 Git 根，同时保持 `refs/asc/live` 与 `rules.json` 校验一致。
