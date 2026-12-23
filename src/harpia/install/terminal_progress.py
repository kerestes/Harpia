"""Dependency-free terminal presentation for installation and update."""

from __future__ import annotations

import os
import sys
import threading
from types import TracebackType
from typing import TextIO

_BANNER = """━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ██╗  ██╗ █████╗ ██████╗ ██████╗ ██╗ █████╗
  ██║  ██║██╔══██╗██╔══██╗██╔══██╗██║██╔══██╗
  ███████║███████║██████╔╝██████╔╝██║███████║
  ██╔══██║██╔══██║██╔══██╗██╔═══╝ ██║██╔══██║
  ██║  ██║██║  ██║██║  ██║██║     ██║██║  ██║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""


def write_safe_text(stream: TextIO, text: str, *, flush: bool = True) -> bool:
    """Write text, ASCII-replacing it on strict encodings.

    Returns True when a write succeeded. A second UnicodeEncodeError is
    safely omitted (returns False) instead of aborting the caller; other
    stream errors propagate so operational failures are not masked.
    """
    try:
        stream.write(text)
        if flush:
            stream.flush()
        return True
    except UnicodeEncodeError:
        try:
            stream.write(text.encode("ascii", errors="replace").decode("ascii"))
            if flush:
                stream.flush()
            return True
        except UnicodeEncodeError:
            return False


def safe_print(
    *args: object,
    sep: str = " ",
    end: str = "\n",
    file: TextIO | None = None,
    flush: bool = False,
) -> None:
    """Print like ``print`` but safely on strict terminal encodings."""
    stream = sys.stdout if file is None else file
    write_safe_text(stream, sep.join(str(arg) for arg in args) + end, flush=flush)


class TerminalProgress:
    """Write complete lines so concurrent diagnostics are not overwritten."""

    def __init__(self, stream: TextIO) -> None:
        self._stream = stream
        self._enabled = stream.isatty()
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stage = ""
        self._frame = 0

    def __enter__(self) -> TerminalProgress:
        if self._enabled:
            try:
                width = os.get_terminal_size(self._stream.fileno()).columns
            except (OSError, ValueError, AttributeError):
                width = 80
            banner = _BANNER if width >= 60 else "────── HARPIA ──────"
            try:
                self._stream.write(banner + "\n")
                self._stream.flush()
            except UnicodeEncodeError:
                try:
                    self._stream.write("------ HARPIA ------\n")
                    self._stream.flush()
                except UnicodeEncodeError:
                    pass
        return self

    def _write_safe(self, text: str) -> None:
        write_safe_text(self._stream, text)

    def diagnostic(self, message: str) -> None:
        self._write_safe(f"Harpia: {message}...\n")

    def _render(self) -> None:
        with self._lock:
            self._write_safe(f"{'|/-'[self._frame % 3]} {self._stage}\n")
            self._frame += 1

    def _run(self) -> None:
        while not self._stop.wait(2):
            self._render()

    def stage(self, message: str) -> None:
        if not self._enabled:
            return
        with self._lock:
            self._stage = message
        self._render()
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
