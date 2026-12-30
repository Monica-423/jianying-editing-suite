import { existsSync, realpathSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { ensure, label, line, read } from './io.mjs';
import { CONTRACT_ID_RE, validateContractManifest } from './topology.mjs';

function envOverrideForSuite(providerName, env = process.env) {
  if (env.ASC_SUITE_MAP) {
    const parsed = JSON.parse(env.ASC_SUITE_MAP);
    if (parsed && typeof parsed === 'object' && typeof parsed[providerName] === 'string' && parsed[providerName].trim()) {
      return resolve(parsed[providerName].trim());
    }
  }
  const envKey = 'ASC_SUITE_' + providerName.toUpperCase().replace(/-/g, '_');
  if (typeof env[envKey] === 'string' && env[envKey].trim()) {
    return resolve(env[envKey].trim());
  }
  return null;
}

function locateFromNearestProductionRegistry(callerRoot, providerName) {
  let current = realpathSync(callerRoot);
  for (let depth = 0; depth < 6; depth++) {
    const parent = dirname(current);
    if (parent === current) break;
    current = parent;
    const regFile = join(current, 'registry.json');
    if (!existsSync(regFile)) continue;
    // Strictly read production registry.json ONLY; never consult registry-dev.json
    const reg = read(regFile);
    if (!Array.isArray(reg?.suites)) continue;
    const found = reg.suites.find(s => s?.name === providerName && typeof s?.path === 'string');
    if (found) {
      const candidate = resolve(current, found.path);
      if (existsSync(candidate)) return realpathSync(candidate);
    }
    break;
  }
  return null;
}

export function resolveCapability(callerRoot, request = {}, { env = process.env } = {}) {
  const root = realpathSync(callerRoot);
  const callerSkill = read(join(root, 'domain', 'skill.json'));
  const { consumes } = validateContractManifest(callerSkill, join(root, 'domain'));

  const contract = line(request.contract, 128);
  ensure(CONTRACT_ID_RE.test(contract), 'Invalid contract identifier: ' + contract);
  const requestedProvider = request.provider ? label(request.provider) : null;

  const declaration = consumes.find(c =>
    c.contract === contract && (!requestedProvider || c.provider === requestedProvider)
  );
  ensure(declaration,
    `Unlisted capability consumption: "${callerSkill.name}" does not declare "${contract}" in domain/skill.json consumes`);

  const providerName = declaration.provider;
  const overrideDir = envOverrideForSuite(providerName, env);
  const providerRoot = (overrideDir && existsSync(overrideDir))
    ? realpathSync(overrideDir)
    : locateFromNearestProductionRegistry(root, providerName);

  if (!providerRoot || !existsSync(join(providerRoot, 'domain', 'skill.json'))) {
    if (declaration.optional) {
      return {
        available: false,
        contract,
        provider: providerName,
        optional: true,
        fallback: declaration.fallback || null
      };
    }
    throw new Error(`Required capability provider "${providerName}" for "${contract}" is unavailable`);
  }

  const providerSkill = read(join(providerRoot, 'domain', 'skill.json'));
  ensure(providerSkill.name === providerName,
    `Resolved suite name mismatch: expected "${providerName}", found "${providerSkill.name}"`);
  const { exports: providerExports } = validateContractManifest(providerSkill, join(providerRoot, 'domain'));
  const exported = providerExports.find(e => e.contract === contract);
  ensure(exported,
    `Provider "${providerName}" does not export contract "${contract}"`);

  const entryPath = exported.entry ? join(providerRoot, exported.entry) : null;
  if (entryPath) {
    ensure(existsSync(entryPath), `Exported CLI entry missing in "${providerName}": ${exported.entry}`);
  }

  return {
    available: true,
    contract,
    kind: exported.kind,
    provider: providerName,
    root: providerRoot,
    ascPath: existsSync(join(providerRoot, 'asc.mjs')) ? join(providerRoot, 'asc.mjs') : null,
    entry: exported.entry || null,
    entryPath,
    summary: exported.summary,
    ...(exported.usage ? { usage: exported.usage } : {})
  };
}
