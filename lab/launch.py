"""Run a new arithmetic role with one search root and a reviewed source closure.

Invoked as a script under -I -S -B. This is an execution consistency check for
trusted programs, not confinement. The parent also checks the staged bytes.
"""

import hashlib
import json
import runpy
import sys
from pathlib import Path


def main():
    allowed = json.loads(sys.argv[1])
    args = sys.argv[2:]
    module = args[0] == "-m"
    root = Path.cwd()
    search = root if module else (root / args[0]).parent
    original = (str(search), *sys.path)
    sys.path = list(original)
    violations = []

    def check(event, args):
        if event in {
            "os.chdir",
            "os.system",
            "os.exec",
            "subprocess.Popen",
            "os.fork",
            "os.posix_spawn",
            "ctypes.dlopen",
        }:
            violations.append("unsupported formal execution: " + event)
            raise RuntimeError(violations[0])
        if event not in {"import", "exec"}:
            return
        if tuple(sys.path) != original:
            violations.append("search path changed")
        if event == "exec":
            name = args[0].co_filename
            if not name.startswith("<"):
                path = Path(name).resolve()
                if path.is_relative_to(root):
                    key = path.relative_to(root).as_posix()
                    if (
                        key not in allowed
                        or hashlib.sha256(path.read_bytes()).hexdigest() != allowed[key]
                    ):
                        violations.append("outside arithmetic role: " + key)
        if violations:
            raise RuntimeError(violations[0])

    sys.addaudithook(check)
    sys.argv = args[1:] if module else args
    try:
        if module:
            runpy.run_module(args[1], run_name="__main__", alter_sys=True)
        else:
            runpy.run_path(args[0], run_name="__main__")
    finally:
        check("import", ())


if __name__ == "__main__":
    main()
