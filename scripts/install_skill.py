#!/usr/bin/env python3
"""Install UNIFYX (Unity UI integration skill by Ali) for Claude Code on this machine.

  python install_skill.py          # copy this folder to ~/.claude/skills/unifyx
  python install_skill.py --link   # link instead (edits in this folder are live)

Also checks Pillow (needed by mock_compare.py) and numpy (faster compare).
"""
import os
import platform
import shutil
import subprocess
import sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(os.path.expanduser("~"), ".claude", "skills", "unifyx")


def install(link):
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    if os.path.lexists(DST):
        if os.path.realpath(DST) == os.path.realpath(SRC):
            print("Already installed (points to this folder):", DST)
            return
        if os.path.islink(DST):
            os.unlink(DST)
        elif getattr(os.path, "isjunction", lambda p: False)(DST):
            os.rmdir(DST)  # removes the junction only
        else:
            shutil.rmtree(DST)
    if link:
        if platform.system() == "Windows":
            subprocess.run(["cmd", "/c", "mklink", "/J", DST, SRC], check=True)
        else:
            os.symlink(SRC, DST)
    else:
        shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"))
    print(("Linked " if link else "Copied ") + SRC + " -> " + DST)


def check_libs():
    for mod, pkg in (("PIL", "Pillow"), ("numpy", "numpy")):
        try:
            __import__(mod)
        except ImportError:
            print("Installing " + pkg)
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg])


if __name__ == "__main__":
    install("--link" in sys.argv)
    check_libs()
    print("Restart Claude Code to pick up the skill.")
