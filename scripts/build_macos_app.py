from __future__ import annotations

import argparse
import json
import os
import plistlib
import shutil
import shlex
import stat
import subprocess
import sys
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "dist" / "GoonerLockSub.app"


def scrub_and_sign(app: Path) -> None:
    subprocess.run(["xattr", "-cr", str(app)], check=False)
    for path, dirs, files in os.walk(app):
        entries = [Path(path), *(Path(path) / name for name in dirs), *(Path(path) / name for name in files)]
        for entry in entries:
            subprocess.run(["xattr", "-c", str(entry)], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sign = subprocess.run(["codesign", "--force", "--deep", "-s", "-", str(app)], check=False)
    if sign.returncode == 0:
        subprocess.run(["codesign", "--verify", "--deep", "--verbose=2", str(app)], check=True)
    else:
        print(
            f"warning: ad-hoc codesign failed for {app}; leaving the local app bundle unsigned.",
            file=sys.stderr,
        )


def build_launcher_app() -> int:
    if APP.exists():
        shutil.rmtree(APP)
    contents = APP / "Contents"
    macos = contents / "MacOS"
    resources = contents / "Resources"
    macos.mkdir(parents=True, exist_ok=True)
    resources.mkdir(parents=True, exist_ok=True)

    plist = {
        "CFBundleDisplayName": "GoonerLockSub",
        "CFBundleExecutable": "GoonerLockSub",
        "CFBundleIdentifier": "com.goonerlock.sub.free",
        "CFBundleName": "GoonerLockSub",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": "3.0.1",
        "CFBundleVersion": "3.0.1",
        "NSHighResolutionCapable": True,
    }
    with (contents / "Info.plist").open("wb") as f:
        plistlib.dump(plist, f)

    python = Path.home() / ".goonerlocksub-venv311" / "bin" / "python"
    if not python.exists():
        python = ROOT / ".venv311" / "bin" / "python"
    if not python.exists():
        python = ROOT / ".venv" / "bin" / "python"
    python_cmd = str(python) if python.exists() else "python3"
    launcher = macos / "GoonerLockSub"
    clang = shutil.which("clang")
    if clang:
        source = ROOT / "build" / "launcher.c"
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(
            textwrap.dedent(
                f"""
                #include <unistd.h>
                #include <stdlib.h>

                int main(int argc, char **argv) {{
                    (void)argc;
                    (void)argv;
                    chdir({json.dumps(str(ROOT))});
                    setenv("PYTHONPATH", {json.dumps(str(ROOT / "src"))}, 1);
                    execl({json.dumps(python_cmd)}, "python", "-m", "goonerlock.app", NULL);
                    return 127;
                }}
                """
            ),
            encoding="utf-8",
        )
        subprocess.run([clang, str(source), "-o", str(launcher)], check=True)
    else:
        launcher.write_text(
            "#!/bin/sh\n"
            f"cd {shlex.quote(str(ROOT))}\n"
            f"export PYTHONPATH={shlex.quote(str(ROOT / 'src'))}${{PYTHONPATH:+:$PYTHONPATH}}\n"
            f"exec {shlex.quote(python_cmd)} -m goonerlock.app \"$@\"\n",
            encoding="utf-8",
        )
        launcher.chmod(launcher.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    icon = ROOT / "src" / "goonerlock" / "assets" / "icons" / "icon.icns"
    if icon.exists():
        shutil.copy2(icon, resources / "icon.icns")
    scrub_and_sign(APP)
    print(f"Wrote source-linked local app bundle: {APP}")
    return 0


def build_self_contained_app() -> int:
    pyinstaller = shutil.which("pyinstaller")
    if pyinstaller:
        entry = ROOT / "build" / "pyinstaller_entry.py"
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text(
            "from goonerlock.app import main\n"
            "raise SystemExit(main())\n",
            encoding="utf-8",
        )
        icon = ROOT / "src" / "goonerlock" / "assets" / "icons" / "icon.icns"
        cmd = [
            pyinstaller,
            "--noconfirm",
            "--windowed",
            "--name",
            "GoonerLockSub",
            "--collect-all",
            "goonerlock",
            "--collect-all",
            "PyQtWebEngine",
            "--hidden-import",
            "PyQt5.QtWebEngineWidgets",
            "--hidden-import",
            "PyQt5.QtWebEngineCore",
            "--hidden-import",
            "PyQt5.QtWebChannel",
        ]
        if icon.exists():
            cmd.extend(["--icon", str(icon)])
        cmd.append(str(entry))
        rc = subprocess.call([
            *cmd,
        ], cwd=str(ROOT))
        if rc == 0 and APP.exists():
            scrub_and_sign(APP)
        return rc

    return build_launcher_app()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--self-contained",
        action="store_true",
        help="Build a PyInstaller bundle. The default is a source-linked local app for development smoke tests.",
    )
    args = parser.parse_args()
    if args.self_contained:
        return build_self_contained_app()
    return build_launcher_app()


if __name__ == "__main__":
    raise SystemExit(main())
