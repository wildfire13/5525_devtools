"""Resolve the four save-lab filesystem settings without executing dotenv files."""
import json
import os
from pathlib import Path

SETTINGS = json.loads(Path(__file__).with_name('path-settings.json').read_text('utf-8'))


def file_entries(file, names):
    entries = {}
    if file is None:
        return entries
    try:
        lines = file.read_text('utf-8-sig').splitlines()
    except FileNotFoundError:
        return entries
    for line in lines:
        key, sep, value = line.partition('=')
        key = key.strip()
        if sep and key in names:
            if key in entries:
                raise ValueError(f'Duplicate .env key: {key}')
            entries[key] = value.strip()
    return entries


def load_paths(root, environ):
    override = environ.get('AKI_SHARED_ENV_FILE')
    if override is not None and not Path(override).is_absolute():
        raise ValueError('AKI_SHARED_ENV_FILE must be an absolute path')
    shared_file = Path(override) if override else (
        Path(SETTINGS['windowsSharedFile']) if os.name == 'nt' else None)
    keys = SETTINGS['keys']
    shared = file_entries(shared_file, set(keys) | set(keys.values()))
    local = file_entries(root / '.env', [k for k, alias in keys.items() if k not in shared and alias not in shared])
    configured = {}
    for key, alias in keys.items():
        shared_key = key if key in shared else alias
        if shared_key in shared:
            value, base = shared[shared_key], shared_file.parent
        elif key in local:
            value, base = local[key], root
        else:
            if key in environ and not environ[key].strip():
                raise ValueError(f'Empty environment setting: {key}')
            continue
        if value.startswith(('"', "'")):
            if len(value) < 2 or value[-1] != value[0]:
                raise ValueError(f'Invalid .env quotes: {key}')
            value = value[1:-1]
        if not value.strip() or '\0' in value:
            raise ValueError(f'Invalid .env path: {key}')
        target = (base / value).resolve()
        if key == 'SAVE_LAB_CACHE_DIR':
            valid = not target.exists() or target.is_dir()
        elif key == 'SAVE_LAB_SAVE_DIR':
            valid = target.is_dir()
        else:
            valid = target.is_file()
        if not valid:
            raise ValueError(f'Invalid .env path: {key}')
        configured[key] = str(target)
    environ.update(configured)
