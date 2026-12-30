import { existsSync, mkdirSync, readFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { attribution, ensure, git, hashFile, json, line, read, safe, save, write } from './io.mjs';
import { fold, snapshot } from './rules.mjs';

export const DEFAULT_COMPACT_THRESHOLD = 24;
const liveRef = 'refs/asc/live';
const indexJsonRel = 'history/index.json';
const indexMdRel = 'history/INDEX.md';

export function commitCount(root) {
  return Number(git(root, 'rev-list', '--count', 'HEAD'));
}

export function readHistoryIndex(root) {
  const file = safe(root, indexJsonRel);
  if (!existsSync(file)) return { schema: 1, epochs: [] };
  const data = read(file);
  ensure(data.schema === 1 && Array.isArray(data.epochs), 'Invalid history/index.json');
  return data;
}

export function compactStatus(root, { threshold = DEFAULT_COMPACT_THRESHOLD } = {}) {
  const limit = Number(threshold);
  ensure(Number.isInteger(limit) && limit >= 2 && limit <= 10000, 'Invalid compact threshold: ' + threshold);
  const commits = commitCount(root);
  const history = readHistoryIndex(root);
  return {
    commits,
    threshold: limit,
    needsCompact: commits >= limit,
    epochs: history.epochs.length,
    lastEpoch: history.epochs.at(-1) ?? null
  };
}

function collectEpochCommits(root) {
  const sep = '\x1e';
  const field = '\x1f';
  const format = `${sep}%H${field}%P${field}%an${field}%ae${field}%aI${field}%s${field}%b${field}`;
  const raw = git(root, '-c', 'core.quotePath=false', 'log', '--reverse', '--name-status', `--format=${format}`);
  const records = [];
  for (const chunk of raw.split(sep)) {
    if (!chunk.trim()) continue;
    const parts = chunk.split(field);
    if (parts.length < 7) continue;
    const [hash, parents, author, email, date, subject, body, tail = ''] = parts;
    const files = tail.split(/\r?\n/).map(l => l.trim()).filter(Boolean).map(l => {
      const cols = l.split('\t');
      return cols.length >= 2 ? { status: cols[0], path: cols.slice(1).join(' -> ') } : { status: '?', path: l };
    });
    records.push({
      hash: hash.trim(),
      parents: parents.trim() ? parents.trim().split(' ') : [],
      author: author.trim(),
      email: email.trim(),
      date: date.trim(),
      subject: subject.trim(),
      body: body.trim(),
      files
    });
  }
  return records;
}

function renderHistoryMarkdown(history) {
  const lines = [
    '# Suite History Archive Index',
    '',
    'Compacted Git epochs are archived losslessly under `history/epoch-NNN.jsonl` with SHA-256 verification.',
    '',
    '| Epoch | Compacted At | Commits | Date Range | Previous HEAD | Active Rules | Archive | SHA-256 (12) |',
    '| :---: | :--- | :---: | :--- | :--- | :---: | :--- | :--- |'
  ];
  for (const ep of history.epochs) {
    const range = `${ep.firstDate.slice(0, 10)} .. ${ep.lastDate.slice(0, 10)}`;
    lines.push(`| \`${ep.epoch}\` | ${ep.compactedAt.slice(0, 19)}Z | ${ep.commits} | ${range} | \`${ep.toCommit.slice(0, 10)}\` | ${ep.activeRules} | [${ep.logFile}](${ep.logFile.replace(/^history\//, '')}) | \`${ep.logSha256.slice(0, 12)}\` |`);
  }
  lines.push('');
  return lines.join('\n');
}

export async function compactHistory(root, {
  threshold = DEFAULT_COMPACT_THRESHOLD,
  force = false,
  harness,
  model,
  validate
} = {}) {
  const status = compactStatus(root, { threshold });
  if (!force && !status.needsCompact) {
    return { compacted: false, ...status };
  }
  ensure(!git(root, 'status', '--porcelain'), 'Commit or clean local edits before compacting history');
  ensure(!existsSync(safe(root, '.local/publishing.json')), 'Resolve interrupted rule publication before compacting');

  const live = snapshot(root);
  const oldHead = git(root, 'rev-parse', 'HEAD');
  const headRules = JSON.parse(git(root, 'show', oldHead + ':rules.json'));
  ensure(json(headRules) === json(live.book), 'Unpublished rules divergence between HEAD and refs/asc/live');
  fold(headRules);

  const commits = collectEpochCommits(root);
  ensure(commits.length > 0, 'No commits to compact');

  const history = readHistoryIndex(root);
  const epochNum = history.epochs.length + 1;
  const epochId = 'epoch-' + String(epochNum).padStart(3, '0');
  const logRel = `history/${epochId}.jsonl`;
  const logFile = safe(root, logRel);
  ensure(!existsSync(logFile), 'Archive epoch already exists: ' + logRel);

  const branch = (() => {
    try { return git(root, 'symbolic-ref', '--short', 'HEAD'); } catch { return 'main'; }
  })();
  const backupRef = 'refs/asc/pre-compact-backup';
  git(root, 'update-ref', backupRef, oldHead);

  const jsonlBody = commits.map(c => JSON.stringify(c)).join('\n') + '\n';
  const entry = {
    epoch: epochId,
    compactedAt: new Date().toISOString(),
    commits: commits.length,
    firstDate: commits[0].date,
    lastDate: commits.at(-1).date,
    fromCommit: commits[0].hash,
    toCommit: oldHead,
    activeRules: Object.keys(live.rules).length,
    ruleEvents: live.book.events.length,
    logFile: logRel,
    logSha256: ''
  };

  let createdOrphan = false;
  try {
    mkdirSync(safe(root, 'history'), { recursive: true });
    write(logFile, jsonlBody);
    entry.logSha256 = hashFile(logFile);

    const updatedHistory = { schema: 1, epochs: [...history.epochs, entry] };
    save(safe(root, indexJsonRel), updatedHistory);
    write(safe(root, indexMdRel), renderHistoryMarkdown(updatedHistory));

    const stageBranch = '_asc_compact_' + epochId;
    git(root, 'checkout', '--orphan', stageBranch);
    createdOrphan = true;
    git(root, 'add', '--all');
    const sign = attribution(harness || process.env.ASC_HARNESS || 'ASC Compact', model || process.env.ASC_MODEL || 'local');
    const message = [
      `ASC compact ${epochId} (${commits.length} commits -> 1)`,
      '',
      'Previous-HEAD: ' + oldHead,
      'Archive: ' + logRel,
      'Archive-SHA256: ' + entry.logSha256,
      sign
    ].join('\n');
    git(root, 'commit', '-m', message);
    const newHead = git(root, 'rev-parse', 'HEAD');

    git(root, 'branch', '-M', stageBranch, branch);
    git(root, 'update-ref', liveRef, newHead, live.commit);

    // Verify rules ledger and domain acceptance on compacted repository
    const after = snapshot(root);
    ensure(after.commit === newHead && json(after.book) === json(live.book), 'Compacted rules snapshot mismatch');
    if (typeof validate === 'function') await validate(after.rules);

    git(root, 'update-ref', '-d', backupRef);
    try { git(root, 'reflog', 'expire', '--expire=now', '--all'); } catch {}
    try { git(root, 'gc', '--prune=now'); } catch {}

    return {
      compacted: true,
      epoch: epochId,
      archivedCommits: commits.length,
      previousHead: oldHead,
      head: newHead,
      archive: logRel,
      archiveSha256: entry.logSha256,
      index: indexMdRel,
      activeRules: Object.keys(after.rules).length
    };
  } catch (error) {
    // Roll back to pre-compact backup if anything fails
    try {
      git(root, 'checkout', '-f', branch);
      git(root, 'reset', '--hard', backupRef);
      git(root, 'update-ref', liveRef, live.commit);
      if (createdOrphan) {
        try { git(root, 'branch', '-D', '_asc_compact_' + epochId); } catch {}
      }
      rmSync(logFile, { force: true });
      git(root, 'update-ref', '-d', backupRef);
    } catch {}
    throw error;
  }
}
