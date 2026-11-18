import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import save_lab

class Settings(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.env=patch.dict(os.environ,{},clear=True);self.env.start();self.addCleanup(self.env.stop)
        self.patch=patch.object(save_lab,'ROOT',self.root);self.patch.start();self.addCleanup(self.patch.stop)
    def config(self,value):
        (self.root/'save-lab.local.json').write_text(json.dumps(value),encoding='utf8')
    def test_optional_file(self):self.assertIsNone(save_lab.configured_save_directory())
    def test_relative_directory(self):
        (self.root/'saves').mkdir();self.config({'python':'','saveDirectory':'saves'})
        self.assertEqual(save_lab.configured_save_directory(),str((self.root/'saves').resolve()))
    def test_invalid_directory(self):
        self.config({'saveDirectory':'missing'})
        with self.assertRaises(save_lab.LabError):save_lab.configured_save_directory()
    def test_invalid_key(self):
        self.config({'runCode':'evil'})
        with self.assertRaises(save_lab.LabError):save_lab.configured_save_directory()
    def test_env_priority(self):
        self.config({'saveDirectory':'missing'});os.environ['SAVE_LAB_SAVE_DIR']=str(self.root)
        self.assertEqual(save_lab.configured_save_directory(),str(self.root.resolve()))
    def test_blank_directory(self):
        self.config({'python':'','saveDirectory':''});self.assertIsNone(save_lab.configured_save_directory())

    def test_shared_project_process_precedence(self):
        shared = self.root/'共通 Folder'
        shared.mkdir()
        file = shared/'.env'
        env = {'AKI_SHARED_ENV_FILE': str(file), 'SAVE_LAB_CACHE_DIR': 'process-cache'}
        save_lab.load_paths(self.root, env)
        self.assertEqual(env['SAVE_LAB_CACHE_DIR'], 'process-cache')
        (self.root/'.env').write_text('SAVE_LAB_CACHE_DIR="local cache"', encoding='utf-8')
        save_lab.load_paths(self.root, env)
        self.assertEqual(Path(env['SAVE_LAB_CACHE_DIR']), (self.root/'local cache').resolve())
        (shared/'Python 日本語.exe').touch()
        file.write_text('SAVE_LAB_CACHE_DIR="shared cache"\nNATIVE5525_PYTHON="Python 日本語.exe"', encoding='utf-8-sig')
        save_lab.load_paths(self.root, env)
        self.assertEqual(Path(env['SAVE_LAB_CACHE_DIR']), (shared/'shared cache').resolve())
        self.assertEqual(Path(env['SAVE_LAB_PYTHON']), (shared/'Python 日本語.exe').resolve())
        for invalid in ('', 'missing.exe', 'a\nSAVE_LAB_PYTHON=b'):
            file.write_text('SAVE_LAB_PYTHON='+invalid, encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'SAVE_LAB_PYTHON'):
                save_lab.load_paths(self.root, env)

if __name__=='__main__':unittest.main()
