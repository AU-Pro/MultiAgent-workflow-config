"""Supply the private workflow entry to sessions started by T3's Cursor SDK worker."""

import json
import os
from pathlib import Path
import subprocess
import sys


def launched_by_t3():
    # T3 starts a shared worker with this subcommand. Its per-provider
    # environment settings do not reach the worker or its session hooks.
    parent = os.getppid()
    while parent > 1:
        process = subprocess.run(
            ["ps", "-ww", "-p", str(parent), "-o", "ppid=,command="],
            capture_output=True,
            text=True,
        )
        if process.returncode:
            return False
        parent_id, command = process.stdout.strip().split(maxsplit=1)
        if command.endswith(" __cursor-sdk-worker"):
            return True
        parent = int(parent_id)
    return False


if __name__ == "__main__":
    result = {}
    if launched_by_t3():
        result["additional_context"] = Path(sys.argv[1]).read_text(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
