import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "AntigravityHanHua_GongJu.py"


class TestInstallDirCLI(unittest.TestCase):
    def _make_fake_app(self, root: Path, macos: bool = False) -> Path:
        app_dir = root / ("Contents/Resources/app" if macos else "resources/app")
        wb_dir = app_dir / "out/vs/code/electron-browser/workbench"
        wb_dir.mkdir(parents=True, exist_ok=True)
        for name in ("workbench.html", "workbench-jetski-agent.html"):
            (wb_dir / name).write_text("<html><body>hello</body></html>", encoding="utf-8")
        (app_dir / "product.json").write_text(json.dumps({"checksums": {}}), encoding="utf-8")
        return app_dir

    def test_install_and_restore_with_install_dir_app_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Antigravity"
            app_dir = self._make_fake_app(root, macos=False)

            res = subprocess.run(
                [sys.executable, str(SCRIPT), "--install-dir", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr)
            self.assertTrue((app_dir / "out/ag_agent_hanhua.js").exists())
            wb = (app_dir / "out/vs/code/electron-browser/workbench/workbench.html").read_text(encoding="utf-8")
            self.assertIn("ag_agent_hanhua.js", wb)

            res_restore = subprocess.run(
                [sys.executable, str(SCRIPT), "--huifu", "--install-dir", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_restore.returncode, 0, msg=res_restore.stderr)
            self.assertFalse((app_dir / "out/ag_agent_hanhua.js").exists())
            wb_after = (app_dir / "out/vs/code/electron-browser/workbench/workbench.html").read_text(encoding="utf-8")
            self.assertNotIn("ag_agent_hanhua.js", wb_after)

    def test_install_dir_accepts_macos_bundle_and_direct_app_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "Antigravity.app"
            app_dir = self._make_fake_app(bundle, macos=True)

            res = subprocess.run(
                [sys.executable, str(SCRIPT), "--install-dir", str(bundle)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr)
            self.assertTrue((app_dir / "out/ag_agent_hanhua.js").exists())

            res2 = subprocess.run(
                [sys.executable, str(SCRIPT), "--huifu", "--install-dir", str(app_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res2.returncode, 0, msg=res2.stderr)
            self.assertFalse((app_dir / "out/ag_agent_hanhua.js").exists())


if __name__ == "__main__":
    unittest.main()
