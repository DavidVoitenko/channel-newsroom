"""Build, archive and exercise the standalone application on its target OS."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener

TARGETS = {
    "macos-arm64": ("darwin", "arm64"),
    "macos-x64": ("darwin", "x86_64"),
    "windows-x64": ("win32", "x86_64"),
    "linux-x64": ("linux", "x86_64"),
}
APP_NAME = "Channel Newsroom"
opener = build_opener(ProxyHandler({}))


def _build(target: str) -> None:
    machine = platform.machine().lower().replace("amd64", "x86_64")
    if (sys.platform, machine) != TARGETS[target]:
        raise SystemExit(f"Incorrect runner for {target}: {sys.platform} {machine}")

    args = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--specpath", "build", "--collect-data", "channel_newsroom",
        "--collect-submodules", "channel_newsroom",
    ]
    if sys.platform == "darwin":
        import tkinter  # noqa: F401 — require the Python build with bundled Tcl/Tk

        args += [
            "--onedir", "--windowed", "--name", APP_NAME,
            "--osx-bundle-identifier", "io.github.davidvoitenko.channel-newsroom",
            "--target-architecture", machine,
        ]
    elif sys.platform == "win32":
        args += ["--onefile", "--windowed", "--name", APP_NAME, "--exclude-module", "tkinter"]
    else:
        args += ["--onefile", "--name", "channel-newsroom", "--exclude-module", "tkinter"]
    subprocess.run(args + ["packaging/desktop_entry.py"], check=True)


def _archive(target: str, scratch: Path) -> Path:
    output = Path("dist/releases").resolve()
    output.mkdir(parents=True, exist_ok=True)
    extracted = scratch / "Extracted application"
    extracted.mkdir()
    base = output / f"channel-newsroom-{target}"
    if sys.platform == "darwin":
        app = f"{APP_NAME}.app"
        to_pack = scratch / "bundle"
        to_pack.mkdir()
        subprocess.run(["ditto", f"dist/{app}", to_pack / app], check=True)
        shutil.copyfile("LICENSE", to_pack / "LICENSE")
        archive = base.with_suffix(".zip")
        subprocess.run(["ditto", "-c", "-k", "--sequesterRsrc", to_pack, archive], check=True)
        subprocess.run(["ditto", "-x", "-k", archive, extracted], check=True)
        return extracted / app / "Contents" / "MacOS" / APP_NAME

    if sys.platform == "win32":
        executable = f"{APP_NAME}.exe"
        archive = base.with_suffix(".zip")
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as package:
            package.write(Path("dist") / executable, executable)
            package.write("LICENSE")
        with zipfile.ZipFile(archive) as package:
            package.extractall(extracted)
    else:
        executable = "channel-newsroom"
        archive = Path(f"{base}.tar.gz")
        with tarfile.open(archive, "w:gz") as package:
            package.add(Path("dist") / executable, executable)
            package.add("LICENSE")
        with tarfile.open(archive) as package:
            package.extractall(extracted, filter="data")
    return extracted / executable


@contextmanager
def _launch(executable: Path, link_path: Path, data_root: Path):
    environment = os.environ.copy()
    for key in ("HOME", "LOCALAPPDATA", "XDG_DATA_HOME"):
        environment[key] = str(data_root)
    process = subprocess.Popen([executable, "--link-file", link_path], env=environment)
    try:
        deadline = time.monotonic() + 25
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError(f"The packaged launcher exited with code {process.returncode}")
            if link_path.is_file():
                url = urlsplit(link_path.read_text(encoding="ascii"))
                if url.fragment.startswith("access=") and len(url.fragment) > len("access="):
                    assert url.hostname == "127.0.0.1" and url.port
                    origin = f"http://{url.netloc}"
                    yield process, origin, {"X-Panel-Token": url.fragment.removeprefix("access=")}
                    return
            time.sleep(0.1)
        raise RuntimeError("The packaged launcher did not start in time")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        link_path.unlink(missing_ok=True)


def _request(origin: str, path: str, headers=None, value=None):
    data = None if value is None else json.dumps(value).encode("utf-8")
    with opener.open(Request(origin + path, data=data, headers=headers or {}), timeout=5) as response:
        body = response.read()
        if response.headers.get_content_type() == "application/json":
            return json.loads(body)
        return body


def _exit(process, origin: str, headers, token: str):
    headers.update({"X-CSRF-Token": token, "Origin": origin, "Content-Type": "application/json"})
    _request(origin, "/api/exit", headers, {})
    assert process.wait(timeout=10) == 0


def _smoke(executable: Path, scratch: Path) -> None:
    link_path = scratch / "private-link.txt"
    data_root = scratch / "User profile"
    draft = {"title": "Packaging smoke test", "source_url": "https://example.org/packaging", "body": "Bundled test"}
    with _launch(executable, link_path, data_root) as (process, origin, headers):
        assert b"<html" in _request(origin, "/")
        assert _request(origin, "/panel.js")
        initial = _request(origin, "/api/drafts", headers)
        assert initial["can_exit"] is True and initial["drafts"] == []
        headers.update({
            "X-CSRF-Token": initial["token"], "Origin": origin, "Content-Type": "application/json",
        })
        result = _request(origin, "/api/drafts", headers, draft)
        assert result["draft"]["title"] == draft["title"]
        _exit(process, origin, headers, initial["token"])
    with _launch(executable, link_path, data_root) as (process, origin, headers):
        queue = _request(origin, "/api/drafts", headers)
        assert [item["title"] for item in queue["drafts"]] == [draft["title"]]
        _exit(process, origin, headers, queue["token"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=TARGETS)
    args = parser.parse_args()
    _build(args.target)
    with tempfile.TemporaryDirectory(prefix="newsroom-desktop-") as temporary:
        scratch = Path(temporary)
        _smoke(_archive(args.target, scratch), scratch)


if __name__ == "__main__":
    main()
