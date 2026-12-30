import { existsSync, readdirSync, readFileSync, realpathSync, statSync } from 'node:fs';
import { dirname, extname, join, relative, resolve } from 'node:path';
import { ensure, label, line, read, within } from './io.mjs';

export const CONTRACT_ID_RE = /^asc\.[a-z0-9]+(?:[.-][a-z0-9]+)*@[1-9][0-9]*$/;

const TEXT_SCAN_EXTS = new Set([
  '.md', '.mjs', '.js', '.cjs', '.ts', '.py', '.ps1', '.sh', '.json', '.yaml', '.yml', '.toml'
]);
const CODE_EXTS = new Set(['.mjs', '.js', '.cjs', '.ts', '.py', '.ps1', '.sh']);
const SKIP_SCAN_SEGMENTS = new Set([
  '.git', 'node_modules', '.local', '__pycache__', '.venv', 'venv',
  'data', 'history', 'blank', 'out', 'soundbanks'
]);
const SKIP_SCAN_BASENAMES = new Set(['package-lock.json']);

// Hardcoded machine workspace paths forbidden inside portable suite sources
const HARD_WORKSPACE_PATH_RE = /[A-Za-z]:[\\/]+(?:ASC[\\/]+suites|SkillWorkspaces)(?:[\\/]|["'`\s]|$)/;
// Relative parent traversal patterns inside code strings
const RELATIVE_PARENT_STRING_RE = /['"`]((?:\.\.[\\/])+[^'"`\r\n]+)['"`]/g;

export function validateContractManifest(skill, domainDir, domainNames = []) {
  const selfName = label(skill.name);
  const listedSet = domainNames.length
    ? new Set(['skill.json', 'adapter.mjs', 'guide.md', 'okf/index.md', ...domainNames.map(n => n.replaceAll('\\', '/'))])
    : new Set();

  const rawExports = skill.exports === undefined ? [] : skill.exports;
  ensure(Array.isArray(rawExports), 'skill.exports must be an array when present');
  const seenExports = new Set();
  const exportsList = rawExports.map(item => {
    ensure(item && typeof item === 'object' && !Array.isArray(item), 'Invalid skill.exports entry');
    const contract = line(item.contract, 128);
    ensure(CONTRACT_ID_RE.test(contract), 'Invalid contract identifier: ' + contract);
    ensure(!seenExports.has(contract), 'Duplicate exported contract: ' + contract);
    seenExports.add(contract);
    const kind = line(item.kind, 32);
    ensure(kind === 'artifact' || kind === 'cli', 'Contract kind must be artifact or cli: ' + contract);
    const summary = line(item.summary, 200);
    const normalized = { contract, kind, summary };
    if (kind === 'cli') {
      const entry = line(item.entry, 160).replaceAll('\\', '/');
      ensure(entry.startsWith('domain/') && !entry.includes('..'),
        'CLI contract entry must stay under domain/: ' + entry);
      const relDomain = entry.slice('domain/'.length);
      if (listedSet.size > 0) {
        ensure(listedSet.has(relDomain), 'CLI contract entry must be listed in skill.files: ' + relDomain);
      }
      if (domainDir) {
        ensure(existsSync(join(domainDir, relDomain)), 'Missing CLI contract entry: ' + entry);
      }
      normalized.entry = entry;
    }
    if (item.usage !== undefined) normalized.usage = line(item.usage, 240);
    return normalized;
  });

  const rawConsumes = skill.consumes === undefined ? [] : skill.consumes;
  ensure(Array.isArray(rawConsumes), 'skill.consumes must be an array when present');
  const seenConsumes = new Set();
  const consumesList = rawConsumes.map(item => {
    ensure(item && typeof item === 'object' && !Array.isArray(item), 'Invalid skill.consumes entry');
    const contract = line(item.contract, 128);
    ensure(CONTRACT_ID_RE.test(contract), 'Invalid consumed contract identifier: ' + contract);
    const provider = label(item.provider);
    ensure(provider !== selfName, 'Suite cannot consume itself: ' + selfName);
    const key = provider + '::' + contract;
    ensure(!seenConsumes.has(key), 'Duplicate consumed contract: ' + key);
    seenConsumes.add(key);
    const optional = item.optional === undefined ? true : item.optional;
    ensure(typeof optional === 'boolean', 'consumes.optional must be boolean: ' + contract);
    const normalized = { contract, provider, optional };
    if (optional) {
      normalized.fallback = line(item.fallback, 240);
    } else if (item.fallback !== undefined) {
      normalized.fallback = line(item.fallback, 240);
    }
    return normalized;
  });

  return { exports: exportsList, consumes: consumesList };
}

export function compileContractCard(skill) {
  const { exports: exp, consumes: con } = validateContractManifest(skill);
  return {
    suite: skill.name,
    exports: exp.map(e => ({
      contract: e.contract,
      kind: e.kind,
      ...(e.entry ? { entry: e.entry } : {}),
      ...(e.usage ? { usage: e.usage } : {}),
      summary: e.summary.slice(0, 120)
    })),
    consumes: con.map(c => ({
      contract: c.contract,
      provider: c.provider,
      optional: c.optional
    }))
  };
}

function shouldSkipRelPath(relPosix) {
  const parts = relPosix.split('/');
  for (let i = 0; i < parts.length - 1; i++) {
    if (SKIP_SCAN_SEGMENTS.has(parts[i])) return true;
  }
  const base = parts[parts.length - 1];
  if (SKIP_SCAN_BASENAMES.has(base)) return true;
  const ext = extname(base).toLowerCase();
  return !TEXT_SCAN_EXTS.has(ext) && base !== 'SKILL.md' && base !== 'GUIDE.md' && base !== 'README.md';
}

export function validateCellTopology(domainDir, skill, domainNames = []) {
  const manifest = validateContractManifest(skill, domainDir, domainNames);
  const parentDir = dirname(domainDir);
  const isAssembledSuite = existsSync(join(parentDir, 'asc.mjs')) && realpathSync(join(parentDir, 'domain')) === realpathSync(domainDir);
  const boundaryRoot = isAssembledSuite ? realpathSync(parentDir) : realpathSync(domainDir);

  for (const rel of domainNames) {
    const relPosix = rel.replaceAll('\\', '/');
    if (shouldSkipRelPath(relPosix)) continue;
    const full = join(domainDir, rel);
    if (!existsSync(full)) continue;
    const stat = statSync(full);
    if (!stat.isFile() || stat.size > 2 * 1024 * 1024) continue;

    if (relPosix === 'source.json') {
      const srcMeta = read(full);
      ensure(!('probeSuite' in srcMeta), 'Cross-suite umbilical field "probeSuite" is forbidden in domain/source.json');
    }

    const content = readFileSync(full, 'utf8');
    const lines = content.split(/\r?\n/);
    const isCode = CODE_EXTS.has(extname(relPosix).toLowerCase());
    const isSecuritySelfTest = /(?:^|\/)(?:test[^/]*|selfcheck)\.[a-z]+$|\.(?:test|spec)\.[a-z]+$/i.test(relPosix);

    for (let i = 0; i < lines.length; i++) {
      const text = lines[i];
      ensure(!HARD_WORKSPACE_PATH_RE.test(text),
        `Hardcoded local workspace path in domain/${relPosix}:${i + 1}`);

      if (isCode && !isSecuritySelfTest && text.includes('..')) {
        RELATIVE_PARENT_STRING_RE.lastIndex = 0;
        let match;
        while ((match = RELATIVE_PARENT_STRING_RE.exec(text)) !== null) {
          const rawTarget = match[1];
          // Ignore synthetic security-test payloads and embedded UI code-generation fixtures
          if (/tenant_|\/x$|\.\.\/input$/.test(rawTarget)) continue;
          const resolved = resolve(dirname(full), rawTarget);
          if (!within(boundaryRoot, resolved)) {
            const escapeRoot = isAssembledSuite ? boundaryRoot : dirname(boundaryRoot);
            if (!within(escapeRoot, resolved)) {
              const escapedSeg = relative(dirname(escapeRoot), resolved).split(/[\\/]+/)[0] || '';
              const looksLikeSuiteSlug = /^[a-z0-9]+(-[a-z0-9]+)*$/.test(escapedSeg)
                && !/^(shared|src|components|server|client|companion|public|docs)$/.test(escapedSeg);
              ensure(!looksLikeSuiteSlug,
                `Cross-suite relative path escape "${rawTarget}" in domain/${relPosix}:${i + 1}`);
            }
          }
        }
      }
    }
  }

  return manifest;
}

function collectActiveSuiteFiles(suiteRoot) {
  const out = [];
  for (const rootDoc of ['SKILL.md', 'README.md']) {
    const p = join(suiteRoot, rootDoc);
    if (existsSync(p) && statSync(p).isFile()) {
      out.push({ abs: p, rel: rootDoc });
    }
  }
  const dom = join(suiteRoot, 'domain');
  const walk = dir => {
    if (!existsSync(dir)) return;
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      if (entry.isSymbolicLink()) continue;
      if (entry.isDirectory()) {
        if (SKIP_SCAN_SEGMENTS.has(entry.name)) continue;
        walk(join(dir, entry.name));
      } else if (entry.isFile()) {
        const abs = join(dir, entry.name);
        const rel = relative(suiteRoot, abs).replaceAll('\\', '/');
        if (shouldSkipRelPath(rel)) continue;
        if (statSync(abs).size <= 2 * 1024 * 1024) out.push({ abs, rel });
      }
    }
  };
  walk(dom);
  return out;
}

function buildSuiteNameRegex(name) {
  const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  // Case-sensitive exact lowercase suite identifier; exclude file extensions like .sculta or URLs/repo owners if needed
  return new RegExp(`(?<![A-Za-z0-9_.-])${escaped}(?![A-Za-z0-9_-])`);
}

function resolveEntryRoot(workspaceRoot, entry) {
  if (!entry?.path) return null;
  const candidate = resolve(workspaceRoot, entry.path);
  return existsSync(candidate) ? realpathSync(candidate) : null;
}

export function auditWorkspaceTopology(workspaceRoot, prodSuites = [], devSuites = []) {
  const violations = [];
  const prodMap = new Map();
  const devNames = new Set((devSuites || []).map(s => s.name).filter(Boolean));

  for (const entry of prodSuites) {
    const suiteRoot = resolveEntryRoot(workspaceRoot, entry);
    if (!suiteRoot) continue;
    const skillPath = join(suiteRoot, 'domain', 'skill.json');
    if (!existsSync(skillPath)) continue;
    const skill = read(skillPath);
    let manifest;
    try {
      manifest = validateContractManifest(skill, join(suiteRoot, 'domain'), skill.files || []);
    } catch (error) {
      violations.push({ kind: 'invalid_manifest', suite: entry.name, message: error.message });
      manifest = { exports: [], consumes: [] };
    }
    prodMap.set(entry.name, {
      name: entry.name,
      root: suiteRoot,
      skill,
      exports: manifest.exports,
      exportsById: new Map(manifest.exports.map(e => [e.contract, e])),
      consumes: manifest.consumes
    });
  }

  // Build adjacency graph from declared consumes
  const adj = new Map();
  for (const name of prodMap.keys()) adj.set(name, new Set());

  for (const [name, node] of prodMap.entries()) {
    for (const c of node.consumes) {
      if (devNames.has(c.provider)) {
        violations.push({
          kind: 'dev_consumption',
          suite: name,
          target: c.provider,
          message: `Production suite "${name}" cannot consume dev-isolated suite "${c.provider}"`
        });
        continue;
      }
      const target = prodMap.get(c.provider);
      if (!target) {
        if (!c.optional) {
          violations.push({
            kind: 'missing_provider',
            suite: name,
            target: c.provider,
            contract: c.contract,
            message: `Required provider "${c.provider}" for contract "${c.contract}" is not registered`
          });
        }
        continue;
      }
      if (!target.exportsById.has(c.contract)) {
        violations.push({
          kind: 'contract_mismatch',
          suite: name,
          target: c.provider,
          contract: c.contract,
          message: `"${name}" consumes "${c.contract}" from "${c.provider}", which exports [${[...target.exportsById.keys()].join(', ')}]`
        });
      }
      adj.get(name).add(c.provider);
    }
  }

  // Scan active files for: (a) dev-suite identifier leaks, (b) undeclared cross-suite links, (c) internal path piercing
  const prodRegexes = new Map([...prodMap.keys()].map(n => [n, buildSuiteNameRegex(n)]));
  const devRegexes = new Map([...devNames].map(n => [n, buildSuiteNameRegex(n)]));

  for (const [name, node] of prodMap.entries()) {
    const declaredProviders = new Set(node.consumes.map(c => c.provider));
    const files = collectActiveSuiteFiles(node.root);
    for (const file of files) {
      const lines = readFileSync(file.abs, 'utf8').split(/\r?\n/);
      for (let i = 0; i < lines.length; i++) {
        const text = lines[i];
        if (HARD_WORKSPACE_PATH_RE.test(text)) {
          violations.push({
            kind: 'hardcoded_workspace_path',
            suite: name,
            location: `${file.rel}:${i + 1}`,
            message: `Hardcoded workspace path in ${name}/${file.rel}:${i + 1}`
          });
        }
        for (const [devName, re] of devRegexes.entries()) {
          if (re.test(text)) {
            violations.push({
              kind: 'dev_leak',
              suite: name,
              target: devName,
              location: `${file.rel}:${i + 1}`,
              message: `Production suite "${name}" references dev-isolated identifier "${devName}" at ${file.rel}:${i + 1}`
            });
          }
        }
        for (const [otherName, re] of prodRegexes.entries()) {
          if (otherName === name) continue;
          if (!re.test(text)) continue;
          if (!declaredProviders.has(otherName)) {
            violations.push({
              kind: 'undeclared_link',
              suite: name,
              target: otherName,
              location: `${file.rel}:${i + 1}`,
              message: `Undeclared cross-suite reference from "${name}" to "${otherName}" at ${file.rel}:${i + 1} (declare in skill.consumes or decouple)`
            });
          } else {
            const internalRe = new RegExp(`${otherName.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}[\\\\/]+domain[\\\\/]+`);
            if (internalRe.test(text)) {
              violations.push({
                kind: 'internal_piercing',
                suite: name,
                target: otherName,
                location: `${file.rel}:${i + 1}`,
                message: `Internal domain path piercing from "${name}" into "${otherName}/domain/..." at ${file.rel}:${i + 1}`
              });
            }
          }
        }
      }
    }
  }

  // Cycle detection (3-color DFS)
  const color = new Map([...prodMap.keys()].map(k => [k, 0]));
  const stack = [];
  const recordedCycles = new Set();
  const dfs = u => {
    color.set(u, 1);
    stack.push(u);
    for (const v of adj.get(u) || []) {
      const c = color.get(v) || 0;
      if (c === 1) {
        const idx = stack.indexOf(v);
        const cycle = [...stack.slice(idx), v];
        const key = [...cycle.slice(0, -1)].sort().join('->');
        if (!recordedCycles.has(key)) {
          recordedCycles.add(key);
          violations.push({
            kind: 'cycle',
            cycle,
            message: `Cyclic suite dependency detected: ${cycle.join(' -> ')}`
          });
        }
      } else if (c === 0) {
        dfs(v);
      }
    }
    stack.pop();
    color.set(u, 2);
  };
  for (const name of prodMap.keys()) {
    if (color.get(name) === 0) dfs(name);
  }

  // Transitive triangle detection: C -> A, A -> B, and C -> B
  for (const [c, cTargets] of adj.entries()) {
    for (const a of cTargets) {
      const aTargets = adj.get(a);
      if (!aTargets) continue;
      for (const b of aTargets) {
        if (b !== c && cTargets.has(b)) {
          violations.push({
            kind: 'transitive_triangle',
            triangle: [c, a, b],
            message: `Transitive over-linking triangle: "${c}" -> "${a}" -> "${b}" while "${c}" also directly links "${b}". Decouple "${b}" from "${a}" into a flat artifact contract or keep "${a}" opaque.`
          });
        }
      }
    }
  }

  // Compute reverse graph & blast radius (upstream dependents impacted if provider changes)
  const rev = new Map([...prodMap.keys()].map(k => [k, new Set()]));
  const edges = [];
  for (const [src, dsts] of adj.entries()) {
    for (const dst of dsts) {
      edges.push({ from: src, to: dst });
      rev.get(dst)?.add(src);
    }
  }

  const nodes = [];
  for (const [name, node] of [...prodMap.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
    const impacted = new Set();
    const queue = [...(rev.get(name) || [])];
    while (queue.length) {
      const cur = queue.shift();
      if (cur !== name && !impacted.has(cur)) {
        impacted.add(cur);
        for (const up of rev.get(cur) || []) queue.push(up);
      }
    }
    nodes.push({
      name,
      exports: node.exports.map(e => e.contract),
      consumes: node.consumes.map(c => ({ contract: c.contract, provider: c.provider, optional: c.optional })),
      outDegree: adj.get(name).size,
      inDegree: rev.get(name).size,
      blastRadius: [...impacted].sort()
    });
  }

  return {
    ok: violations.length === 0,
    suiteCount: prodMap.size,
    edgeCount: edges.length,
    edges,
    nodes,
    violations,
    mermaid: renderTopologyMermaid(nodes, prodMap)
  };
}

export function renderTopologyMermaid(nodes, prodMap) {
  const lines = ['flowchart LR'];
  for (const n of nodes) {
    if (n.inDegree === 0 && n.outDegree === 0 && n.exports.length === 0) continue;
    const safeId = n.name.replace(/-/g, '_');
    lines.push(`  ${safeId}["${n.name}"]`);
  }
  for (const n of nodes) {
    const node = prodMap.get(n.name);
    if (!node) continue;
    const srcId = n.name.replace(/-/g, '_');
    for (const c of node.consumes) {
      if (!prodMap.has(c.provider)) continue;
      const dstId = c.provider.replace(/-/g, '_');
      const arrow = c.optional ? '-.->' : '-->';
      lines.push(`  ${srcId} ${arrow}|"${c.contract}"| ${dstId}`);
    }
  }
  return lines.join('\n');
}
