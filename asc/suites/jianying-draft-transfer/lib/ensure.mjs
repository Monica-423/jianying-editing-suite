import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { git, label, read, safe, save } from './io.mjs';
import { commitCount, compactStatus, DEFAULT_COMPACT_THRESHOLD } from './compact.mjs';

const DEFAULT_MAX_AGE_MS = 24 * 3600 * 1000;

export function stampPath(root) {
  return safe(root, '.local/ready.stamp.json');
}

export function writeReadyStamp(root, { head, runtimeHash, activeCommit, commits, threshold = DEFAULT_COMPACT_THRESHOLD }) {
  const payload = {
    schema: 1,
    head,
    commits: typeof commits === 'number' ? commits : commitCount(root),
    runtimeHash: runtimeHash || null,
    activeCommit: activeCommit || null,
    checkedAt: new Date().toISOString(),
    threshold
  };
  save(stampPath(root), payload);
  return payload;
}

function countPendingInbox(root) {
  const inbox = safe(root, '.local/inbox');
  if (!existsSync(inbox)) return 0;
  return readdirSync(inbox).filter(f => f.endsWith('.json')).length;
}

function boundHostFilesHealthy(root, skillName) {
  const config = safe(root, '.local/hosts.json');
  if (!existsSync(config)) return true;
  const hosts = read(config);
  if (!Array.isArray(hosts) || !hosts.length) return true;
  const name = label(skillName);
  for (const item of hosts) {
    const folder = typeof item === 'string' ? item : item?.folder;
    const entryName = typeof item === 'object' && (item?.name || item?.entryName) ? (item.name || item.entryName) : name;
    if (!folder || !existsSync(join(folder, entryName, 'SKILL.md'))) return false;
  }
  return true;
}

function runtimeStateMatches(root, expectedHash) {
  const installedFile = safe(root, '.local/runtime/installed.json');
  if (!existsSync(installedFile)) return false;
  try {
    const installed = read(installedFile);
    return Boolean(expectedHash && installed.hash === expectedHash);
  } catch {
    return false;
  }
}

export async function ensureReady(root, skill, {
  force = false,
  maxAgeMs = DEFAULT_MAX_AGE_MS,
  threshold = DEFAULT_COMPACT_THRESHOLD,
  pulseFn
} = {}) {
  const head = git(root, 'rev-parse', 'HEAD');
  const pendingInbox = countPendingInbox(root);
  const compact = compactStatus(root, { threshold });
  const file = stampPath(root);

  if (!force && pendingInbox === 0 && existsSync(file)) {
    try {
      const stamp = read(file);
      const age = Date.now() - Date.parse(stamp.checkedAt || 0);
      if (stamp.head === head && age >= 0 && age < maxAgeMs
        && runtimeStateMatches(root, stamp.runtimeHash)
        && boundHostFilesHealthy(root, skill.name)) {
        return {
          suite: skill.name,
          ok: true,
          fastPath: true,
          repaired: false,
          head,
          pendingInbox: 0,
          compact
        };
      }
    } catch {}
  }

  const pulse = await pulseFn();
  const runtimeHash = pulse?.acceptance?.runtime || null;
  const afterCompact = compactStatus(root, { threshold });
  writeReadyStamp(root, {
    head: pulse.head || head,
    commits: afterCompact.commits,
    runtimeHash,
    activeCommit: pulse.active,
    threshold
  });
  return {
    suite: skill.name,
    ok: Boolean(pulse.ok),
    fastPath: false,
    repaired: true,
    head: pulse.head || head,
    active: pulse.active,
    hosts: pulse.hosts,
    processed: pulse.processed,
    compact: afterCompact
  };
}
