"""Write and inspect the Markdown task/result pairs for one i.MX case."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import sys
from tempfile import mkstemp
from typing import Iterator


WORK_ROOT = Path(__file__).resolve().parents[5] / "support_level" / "work"
STEPS = ("compile", "board-exec")
RECORD_NAME = re.compile(r"([0-9]{2,})-(compile|board-exec)-(task|result)\.md")


def case_ledger(case: Path) -> Path:
    case = case.resolve()
    if case.parent != WORK_ROOT.resolve() or not case.is_dir():
        raise ValueError(f"expected a case directory directly under {WORK_ROOT}: {case}")
    directory = case / "leger"
    if directory.resolve() != directory:
        raise ValueError(f"expected a local case leger directory: {directory}")
    if directory.exists() and not directory.is_dir():
        raise ValueError(f"expected a directory at {directory}")
    return directory


@contextmanager
def ledger_lock(directory: Path) -> Iterator[None]:
    directory.mkdir(exist_ok=True)
    lock = directory / ".workflow.lock"
    if lock.is_symlink():
        raise ValueError(f"unexpected linked workflow lock: {lock}")
    with lock.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def read_body(source: str) -> str:
    if source == "-":
        body = sys.stdin.buffer.read().decode("utf-8-sig")
    else:
        body = Path(source).read_text(encoding="utf-8-sig")
    body = body.replace("\r\n", "\n").rstrip()
    if not body.strip():
        raise ValueError("task or result Markdown is empty")
    return body + "\n"


def publish(path: Path, body: str) -> None:
    descriptor, name = mkstemp(dir=path.parent, prefix=".workflow-")
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def record_names(directory: Path) -> list[tuple[int, str, str]]:
    records = []
    for path in directory.iterdir():
        match = RECORD_NAME.fullmatch(path.name)
        if match and path.is_file() and not path.is_symlink():
            number, step, kind = match.groups()
            records.append((int(number), step, kind))
    return sorted(records)


def issue(directory: Path, step: str, body: str) -> Path:
    with ledger_lock(directory):
        last = max((number for number, _, _ in record_names(directory)), default=0)
        task = directory / f"{last + 1:02d}-{step}-task.md"
        if task.exists() or task.is_symlink():
            raise ValueError(f"task path already exists: {task}")
        publish(task, body)
    return task


def record(directory: Path, task_name: str, body: str) -> Path:
    match = RECORD_NAME.fullmatch(task_name)
    if not match or match[3] != "task":
        raise ValueError("expected the exact task filename from this case's leger directory")
    result = directory / f"{match[1]}-{match[2]}-result.md"
    with ledger_lock(directory):
        task = directory / task_name
        if not task.is_file() or task.is_symlink():
            raise ValueError(f"task not found: {task}")
        if result.is_symlink():
            raise ValueError(f"unexpected linked result: {result}")
        if result.exists():
            saved = result.read_text(encoding="utf-8")
            if saved != body:
                raise ValueError(f"result already recorded: {result}")
        else:
            publish(result, body)
    return result


def show(directory: Path) -> None:
    records = record_names(directory) if directory.is_dir() else []
    tasks = {(number, step) for number, step, kind in records if kind == "task"}
    results = {(number, step) for number, step, kind in records if kind == "result"}
    if not records:
        print("No workflow steps recorded.")
    for number, step in sorted(tasks | results):
        pair = (number, step)
        if pair not in tasks:
            print(f"{number:02d}-{step}-result.md\tmissing task")
        else:
            outcome = f"{number:02d}-{step}-result.md" if pair in results else "awaiting result"
            print(f"{number:02d}-{step}-task.md\t{outcome}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "status"):
        commands.add_parser(name).add_argument("case", type=Path)
    issue_parser = commands.add_parser("issue")
    issue_parser.add_argument("case", type=Path)
    issue_parser.add_argument("step", choices=STEPS)
    issue_parser.add_argument("body", help="UTF-8 Markdown file or - for standard input")
    record_parser = commands.add_parser("record")
    record_parser.add_argument("case", type=Path)
    record_parser.add_argument("task", help="task filename in leger, without the directory prefix")
    record_parser.add_argument("body", help="UTF-8 Markdown file or - for standard input")
    args = parser.parse_args()

    try:
        directory = case_ledger(args.case)
        if args.command == "init":
            directory.mkdir(exist_ok=True)
            print(directory)
        elif args.command == "status":
            show(directory)
        elif args.command == "issue":
            print(issue(directory, args.step, read_body(args.body)).name)
        else:
            print(record(directory, args.task, read_body(args.body)).name)
    except (OSError, ValueError) as exc:
        print(f"workflow: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
