from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class WorkflowCliTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.cli = self.root / "workspace/.agents/skills/workflow/scripts/workflow.py"
        self.cli.parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name("workflow.py"), self.cli)
        self.case = self.root / "support_level/work/example"
        self.case.mkdir(parents=True)
        self.leger = self.case / "leger"

    def run_cli(self, *args, body=None, code=0):
        result = subprocess.run(
            [sys.executable, "-B", str(self.cli), *map(str, args)],
            input=body,
            encoding="utf-8",
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def test_compile_board_and_reissue(self):
        self.run_cli("init", self.case)
        self.assertTrue(self.leger.is_dir())

        task_body = self.root / "task.md"
        task_body.write_text("生成本次验证的镜像。\n", encoding="utf-8")
        compiled = self.run_cli("issue", self.case, "compile", task_body).stdout.strip()
        self.assertEqual(compiled, "01-compile-task.md")
        self.assertEqual(
            (self.leger / compiled).read_text(encoding="utf-8"), "生成本次验证的镜像。\n"
        )
        self.assertIn("awaiting result", self.run_cli("status", self.case).stdout)
        self.run_cli("record", self.case, compiled, "-", body="构建完成。见 state/handoff.yaml")

        board = self.run_cli("issue", self.case, "board-exec", "-", body="验证 U-Boot").stdout.strip()
        self.assertEqual(board, "02-board-exec-task.md")
        self.run_cli("record", self.case, board, "-", body="阻塞：未观察到 U-Boot 输出。见 state/ledger.yaml")
        status = self.run_cli("status", self.case).stdout
        self.assertIn("01-compile-task.md\t01-compile-result.md", status)
        self.assertIn("02-board-exec-task.md\t02-board-exec-result.md", status)
        self.assertNotIn("awaiting result", status)
        self.assertEqual(
            self.run_cli("issue", self.case, "compile", "-", body="重编镜像").stdout.strip(),
            "03-compile-task.md",
        )

    def test_retry_result_without_overwriting(self):
        name = self.run_cli("issue", self.case, "compile", "-", body="build").stdout.strip()
        first = self.run_cli("record", self.case, name, "-", body="blocked").stdout.strip()
        self.run_cli("record", self.case, name, "-", body="blocked")
        error = self.run_cli("record", self.case, name, "-", body="passed", code=2)
        self.assertIn("result already recorded", error.stderr)
        self.assertEqual((self.leger / first).read_text(encoding="utf-8"), "blocked\n")
        error = self.run_cli(
            "record", self.case, "01-board-exec-task.md", "-", body="wrong step", code=2,
        )
        self.assertIn("task not found", error.stderr)

    def test_rejects_invalid_case_and_empty_task(self):
        self.run_cli("init", self.root, code=2)
        self.run_cli("issue", self.case, "compile", "-", body="   ", code=2)
        self.assertFalse(self.leger.exists())

    def test_concurrent_issuance_uses_unique_numbers(self):
        def issue(step):
            return self.run_cli("issue", self.case, step, "-", body=step).stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as executor:
            names = list(executor.map(issue, ("compile", "board-exec")))

        self.assertEqual({name.split("-", 1)[0] for name in names}, {"01", "02"})
        self.assertEqual({path.name for path in self.leger.glob("*.md")}, set(names))


if __name__ == "__main__":
    unittest.main()
