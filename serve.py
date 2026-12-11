#!/usr/bin/env python3
"""TCP wrapper for the decompressor (Ticket #012).

Port 8098 -> ./lz-hard  (PIE + ASLR + strong canary)

Each TCP connection gets a fresh process; socket bytes are pumped to its
stdin and its stdout back to the socket. LZ_DEBUG=1 leaves the CI smoke-test
leak channel open (documented in the README).  The easy no-PIE variant has
been removed from the event challenge.

The Adwa CTF platform injects the real flag as FLAG/ADWA_FLAG/CHALLENGE_FLAG
and/or writes a flag file before the container starts.  We materialise the env
flag as /flag when possible, then unset the env vars before spawning the PWN
processes so a player cannot simply read the environment.
"""
import os
import socketserver
import subprocess
import threading
from pathlib import Path

FLAG_ENV_KEYS = ("FLAG", "ADWA_FLAG", "CHALLENGE_FLAG")
FLAG_FILES = (Path("/flag"), Path("/flag.txt"), Path("/app/flag.txt"))


def prepare_flag():
    flag = next((os.environ[k] for k in FLAG_ENV_KEYS if os.environ.get(k)), None)
    have_file = any(p.is_file() for p in FLAG_FILES)
    if flag and not have_file:
        try:
            Path("/flag").write_text(flag + "\n", encoding="utf-8")
            os.chmod("/flag", 0o644)
            have_file = True
        except OSError:
            # Read-only rootfs: leave the env vars in place; win() falls back
            # to getenv() in that deployment mode.
            pass
    if have_file:
        for key in FLAG_ENV_KEYS:
            os.environ.pop(key, None)


class LzHandler(socketserver.BaseRequestHandler):
    binary = None

    def handle(self):
        env = dict(os.environ, LZ_DEBUG="1", PATH="/usr/bin:/bin")
        proc = subprocess.Popen(
            [self.binary],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, env=env, cwd="/app",
        )

        def pump_out():
            try:
                while True:
                    chunk = proc.stdout.read1(4096)
                    if not chunk:
                        break
                    self.request.sendall(chunk)
            except OSError:
                pass
            finally:
                try:
                    self.request.shutdown()
                except OSError:
                    pass

        def pump_in():
            try:
                while True:
                    chunk = self.request.recv(4096)
                    if not chunk:
                        break
                    proc.stdin.write(chunk)
                    proc.stdin.flush()
            except OSError:
                pass
            finally:
                try:
                    proc.stdin.close()
                except OSError:
                    pass

        t1 = threading.Thread(target=pump_out, daemon=True)
        t2 = threading.Thread(target=pump_in, daemon=True)
        t1.start(); t2.start()
        proc.wait()
        t1.join(timeout=5)
        t2.join(timeout=1)


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    prepare_flag()
    hard = Server(("0.0.0.0", 8098), type("H", (LzHandler,), {"binary": "/app/lz-hard"}))
    print("[serve] lz-hard on :8098")
    hard.serve_forever()


if __name__ == "__main__":
    main()
