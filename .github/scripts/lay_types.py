"""Makes the installed Claude Code write its mod API type file, with no login, and copies it out.

Usage: python3 .github/scripts/lay_types.py OUT_FILE [SECONDS]

Why this way: the npm package ships only the tool input types (sdk-tools.d.ts). The mod API types
(`$`, `on(event)`, render sites) are written by the running engine, as
`.claude-plugin/types/claude-code/index.d.ts` beside a mod it loads in an interactive session.
`claude -p` and `claude plugin validate` do not write them.

So this starts an interactive `claude --plugin-dir <dummy mod>` on a pseudo-terminal, with:
  - a fresh HOME in a temp folder (nothing of any account),
  - a made-up API key and a base URL that goes nowhere (no request leaves, no login happens),
  - the first-run questions already answered in that HOME's .claude.json,
waits until the file appears, stops the session, and copies the file to OUT_FILE.
Exit 0: written. Exit 2: the engine did not write it in time (a tooling failure, not an API change).
"""
import json
import os
import pty
import select
import shutil
import signal
import sys
import tempfile
import time

KEY = "offline-type-dump-no-real-key-00000"


def main():
    out = sys.argv[1]
    limit = float(sys.argv[2]) if len(sys.argv) > 2 else 90.0
    work = tempfile.mkdtemp(prefix="api-watch-")
    home = os.path.join(work, "home")
    mod = os.path.join(work, "mod")
    os.makedirs(home)
    os.makedirs(os.path.join(mod, ".claude-plugin"))
    os.makedirs(os.path.join(mod, "hooks"))
    with open(os.path.join(mod, ".claude-plugin", "plugin.json"), "w") as f:
        json.dump({"name": "api-watch-probe", "version": "0.0.0", "description": "Makes the engine write its types."}, f)
    with open(os.path.join(mod, "hooks", "hooks.json"), "w") as f:
        json.dump({"modules": ["./register.ts"]}, f)
    with open(os.path.join(mod, "hooks", "register.ts"), "w") as f:
        f.write("import type { Register } from 'claude-code'\n"
                "export const register: Register = on => {\n  on('tool.call', async ($, e, next) => next(e))\n}\n")
    with open(os.path.join(home, ".claude.json"), "w") as f:
        json.dump({"hasCompletedOnboarding": True, "theme": "dark", "numStartups": 5,
                   "customApiKeyResponses": {"approved": [KEY[-20:]], "rejected": []},
                   "projects": {work: {"hasTrustDialogAccepted": True}}}, f)
    target = os.path.join(mod, ".claude-plugin", "types", "claude-code", "index.d.ts")
    env = {"PATH": os.environ["PATH"], "HOME": home, "TERM": "xterm-256color", "ANTHROPIC_API_KEY": KEY,
           "ANTHROPIC_BASE_URL": "http://127.0.0.1:9", "DISABLE_AUTOUPDATER": "1",
           "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(work)
        os.execvpe("claude", ["claude", "--plugin-dir", mod], env)
    ok = False
    end = time.time() + limit
    last = -1
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.5)
        if r:
            try:
                if not os.read(fd, 65536):
                    break
            except OSError:
                break
        if os.path.exists(target):
            size = os.path.getsize(target)
            if size > 100000 and size == last:
                ok = True
                break
            last = size
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.kill(pid, sig)
            time.sleep(1)
            os.waitpid(pid, os.WNOHANG)
        except (OSError, ChildProcessError):
            break
    code = 0
    if not ok:
        print("lay_types: the engine did not write the type file within %ds" % limit, file=sys.stderr)
        code = 2
    else:
        shutil.copyfile(target, out)
        with open(out, encoding="utf-8") as f:
            print("lay_types: " + f.readline().strip())
    return code


if __name__ == "__main__":
    sys.exit(main())
