import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


@unittest.skipUnless(sys.platform == 'win32', 'Windows 文件锁')
class SingleInstanceTest(unittest.TestCase):
    def test_other_process_can_start_after_lock_is_released(self):
        from codes.logic.single_instance import acquire_instance_lock

        check = (
            'import sys, tempfile; tempfile.tempdir = sys.argv[1]; '
            'from codes.logic.single_instance import acquire_instance_lock; '
            'lock = acquire_instance_lock(); print(lock is not None)'
        )

        def can_start(directory):
            return subprocess.check_output(
                [sys.executable, '-B', '-c', check, directory],
                cwd=Path(__file__).resolve().parents[1], text=True, timeout=10,
            ).strip()

        with tempfile.TemporaryDirectory() as directory:
            with patch('codes.logic.single_instance.gettempdir', return_value=directory):
                with acquire_instance_lock():
                    self.assertEqual(can_start(directory), 'False')
                self.assertEqual(can_start(directory), 'True')

    def test_unavailable_file_is_not_a_duplicate(self):
        from codes.logic.single_instance import acquire_instance_lock

        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'tagdox.lock').mkdir()
            with patch('codes.logic.single_instance.gettempdir', return_value=directory):
                with self.assertRaises(OSError):
                    acquire_instance_lock()
