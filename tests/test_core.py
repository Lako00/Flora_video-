import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from flora.core import Projects, diagnose

class ProjectTests(unittest.TestCase):
    def test_create_list_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Projects(Path(tmp))
            with patch("flora.core.probe", return_value={"width": 640}):
                pid = db.create("Teste", "sample.mp4", b"fixture")
            self.assertEqual(db.get(pid)["title"], "Teste")
            self.assertEqual(db.media(pid).read_bytes(), b"fixture")
            self.assertEqual(len(db.list()), 1)
            db.delete(pid)
            self.assertEqual(db.list(), [])
            self.assertFalse((Path(tmp) / pid).exists())

    def test_invalid_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Projects(Path(tmp))
            with self.assertRaises(ValueError):
                db.create("Teste", "file.exe", b"abc")

    def test_probe_failure_removes_upload(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Projects(Path(tmp))
            with patch("flora.core.probe", side_effect=ValueError("invalid")):
                with self.assertRaises(ValueError):
                    db.create("Teste", "bad.mp4", b"abc")
            self.assertEqual(db.list(), [])
            self.assertFalse(any(p.is_dir() for p in Path(tmp).iterdir()))

    def test_diagnostics(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("Python", diagnose(Path(tmp)))

if __name__ == "__main__":
    unittest.main()
