"""Start the local panel from a desktop bundle."""

from __future__ import annotations

import argparse
import os
import sqlite3
import ssl
import subprocess
import sys
from pathlib import Path
from threading import Thread

from .panel import make_server

APP_NAME = "Channel Newsroom"
BROWSER_ERROR = "Set a default web browser and open Channel Newsroom again."


def data_directory() -> Path:
    home = Path.home()
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / APP_NAME
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local"
        return Path(base) / APP_NAME
    base = Path(os.environ.get("XDG_DATA_HOME", ""))
    if not base.is_absolute():
        base = home / ".local" / "share"
    return base / "channel-newsroom"


def _open_browser(link: str) -> bool:
    try:
        if sys.platform == "win32":
            import ctypes

            frozen_directory = getattr(sys, "_MEIPASS", None)
            if frozen_directory is not None:
                ctypes.windll.kernel32.SetDllDirectoryW(None)
            try:
                os.startfile(link)
            finally:
                if frozen_directory is not None:
                    ctypes.windll.kernel32.SetDllDirectoryW(frozen_directory)
            return True

        environment = os.environ.copy()
        if sys.platform == "darwin":
            opener = "/usr/bin/open"
        else:
            opener = "xdg-open"
            if getattr(sys, "frozen", False):
                original = environment.pop("LD_LIBRARY_PATH_ORIG", None)
                if original is None:
                    environment.pop("LD_LIBRARY_PATH", None)
                else:
                    environment["LD_LIBRARY_PATH"] = original
        process = subprocess.Popen(
            [opener, link],
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        try:
            return process.wait(timeout=3) == 0
        except subprocess.TimeoutExpired:
            # Some desktop environments wait for the browser to close.
            Thread(target=process.wait, daemon=True).start()
            return True
    except OSError:
        return False


def _show_error(message: str) -> None:
    if sys.stderr is not None:
        print(f"{APP_NAME}: {message}", file=sys.stderr, flush=True)
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, message, APP_NAME, 0x10)
    elif sys.platform == "darwin":
        from tkinter import Tk, TclError, messagebox

        try:
            root = Tk(className=APP_NAME)
            root.withdraw()
            messagebox.showerror(APP_NAME, message, parent=root)
            root.destroy()
        except TclError:
            pass


def _run_app(server, link: str) -> int:
    if sys.platform != "darwin":
        if not _open_browser(link):
            _show_error(BROWSER_ERROR)
            return 1
        server.serve_forever()
        return 0

    from tkinter import Tk, TclError, messagebox

    try:
        root = Tk(className=APP_NAME)
    except TclError as error:
        raise OSError("Could not start the desktop session.") from error
    root.withdraw()
    browser_failed = False

    def open_panel():
        nonlocal browser_failed
        if not _open_browser(link):
            messagebox.showerror(APP_NAME, BROWSER_ERROR, parent=root)
            browser_failed = True
            root.quit()

    def check_server():
        if worker.is_alive():
            root.after(100, check_server)
        else:
            root.quit()

    worker = Thread(target=server.serve_forever)
    worker.start()
    root.createcommand("::tk::mac::ReopenApplication", open_panel)
    root.createcommand("::tk::mac::Quit", root.quit)
    root.after_idle(open_panel)
    root.after(100, check_server)
    try:
        root.mainloop()
    finally:
        server.shutdown()
        worker.join()
        root.destroy()
    return int(browser_failed)


def _write_link(path: Path, link: str) -> None:
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as output:
        output.write(link + "\n")


def _configure_tls() -> None:
    # The frozen Python's default CA file can point into its build host.
    if getattr(sys, "frozen", False):
        import certifi

        bundle = certifi.where()
        if not ssl.create_default_context(cafile=bundle).cert_store_stats()["x509_ca"]:
            raise OSError("The bundled certificate file is empty.")
        os.environ.setdefault("SSL_CERT_FILE", bundle)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="channel-newsroom-desktop")
    parser.add_argument("--data-dir", type=Path, default=data_directory())
    parser.add_argument(
        "--link-file",
        type=Path,
        help="write the private panel link to a new file without opening a browser",
    )
    args = parser.parse_args(argv)
    try:
        _configure_tls()
        args.data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        database = args.data_dir / "newsroom.sqlite3"
        with make_server(database, port=0, allow_exit=True) as server:
            link = f"http://127.0.0.1:{server.server_port}/#access={server.access_token}"
            if args.link_file is not None:
                _write_link(args.link_file, link)
                server.serve_forever()
                return 0
            return _run_app(server, link)
    except KeyboardInterrupt:
        return 0
    except (OSError, sqlite3.Error) as error:
        if args.link_file is not None:
            raise
        _show_error(f"Could not start the local queue.\n\n{error}")
        return 1
