'use strict';
const fs = require('node:fs');
const path = require('node:path');
const settings = require('./path-settings.json');

function fileEntries(file, names) {
  const entries = new Map();
  if (!file) return entries;
  let text;
  try { text = fs.readFileSync(file, 'utf8'); }
  catch (error) { if (error.code === 'ENOENT') return entries; throw error; }
  for (const line of text.split(/\r?\n/)) {
    const i = line.indexOf('=');
    if (i < 0) continue;
    const key = line.slice(0,i).trim();
    if (!names.includes(key)) continue;
    if (entries.has(key)) throw Error('Duplicate .env key: ' + key);
    entries.set(key, line.slice(i+1).trim());
  }
  return entries;
}

function loadPaths(root, env) {
  const override = env.AKI_SHARED_ENV_FILE;
  if (override !== undefined && !path.isAbsolute(override)) throw Error('AKI_SHARED_ENV_FILE must be an absolute path');
  const sharedFile = override ?? (process.platform === 'win32' ? settings.windowsSharedFile : null);
  const keys = Object.keys(settings.keys);
  const shared = fileEntries(sharedFile, keys.concat(Object.values(settings.keys).filter(Boolean)));
  const localFile = path.join(root, '.env');
  const local = fileEntries(localFile, keys.filter(key => !shared.has(key) && !shared.has(settings.keys[key])));
  const configured = {};
  for (const key of keys) {
    const sharedKey = shared.has(key) ? key : settings.keys[key];
    const fromShared = shared.has(sharedKey);
    if (!fromShared && !local.has(key)) {
      if (key in env && !env[key].trim()) throw Error('Empty environment setting: ' + key);
      continue;
    }
    let value = fromShared ? shared.get(sharedKey) : local.get(key);
    if (/^['"]/.test(value)) {
      if (value.length < 2 || value.at(-1) !== value[0]) throw Error('Invalid .env quotes: ' + key);
      value = value.slice(1,-1);
    }
    if (!value.trim() || value.includes('\0')) throw Error('Invalid .env path: ' + key);
    const resolved = path.resolve(path.dirname(fromShared ? sharedFile : localFile), value);
    const stat = fs.statSync(resolved, {throwIfNoEntry:false});
    const valid = key === 'SAVE_LAB_CACHE_DIR' ? !stat || stat.isDirectory() :
      key === 'SAVE_LAB_SAVE_DIR' ? stat?.isDirectory() : stat?.isFile();
    if (!valid) throw Error('Invalid .env path: ' + key);
    configured[key] = resolved;
  }
  Object.assign(env, configured);
  return configured;
}

module.exports = {loadPaths};
