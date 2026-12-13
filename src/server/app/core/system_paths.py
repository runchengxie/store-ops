# Adapted from Hector-xue/IvyeaOps PR 180 (1339efd).

from __future__ import annotations

import os
import sys
from collections.abc import Iterable, Mapping
from pathlib import PurePosixPath, PureWindowsPath

LINUX_DIRS = (
    "/proc",
    "/sys",
    "/dev",
    "/boot",
    "/etc",
    "/usr",
    "/lib",
    "/lib64",
    "/sbin",
    "/bin",
    "/var/lib",
    "/var/log",
    "/run",
)


MACOS_DIRS = (
    "/System",
    "/Library",
    "/private/etc",
    "/private/var/db",
    "/private/var/log",
    "/private/var/run",
    "/private/var/root",
)

_WINDOWS_ENV_DIRS = (
    ("SystemRoot", r"C:\Windows"),
    ("ProgramFiles", r"C:\Program Files"),
    ("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    ("ProgramW6432", r"C:\Program Files"),
    ("ProgramData", r"C:\ProgramData"),
)

_WINDOWS_DRIVE_DIRS = ("$Recycle.Bin", "System Volume Information", "Recovery", "Boot")


def windows_dirs(env: Mapping[str, str] | None = None) -> tuple[str, ...]:
    env = os.environ if env is None else env
    out = [env.get(k) or default for k, default in _WINDOWS_ENV_DIRS]
    drive = (env.get("SystemDrive") or "C:").rstrip("\\/")
    out += [f"{drive}\\{d}" for d in _WINDOWS_DRIVE_DIRS]
    return tuple(dict.fromkeys(out))


def _under_posix(path: str, base: str, *, fold: bool) -> bool:
    p, b = str(PurePosixPath(path)), str(PurePosixPath(base))
    if fold:
        p, b = p.casefold(), b.casefold()
    return p == b or p.startswith(b.rstrip("/") + "/")


def _under_windows(path: str, base: str) -> bool:
    if path.startswith("\\\\?\\"):
        path = path[4:]
    p, b = str(PureWindowsPath(path)).casefold(), str(PureWindowsPath(base)).casefold()
    return p == b or p.startswith(b.rstrip("\\") + "\\")


def under(path: str, base: str, platform: str | None = None) -> bool:
    platform = platform or sys.platform
    if platform.startswith("win"):
        return _under_windows(path, base)
    return _under_posix(path, base, fold=(platform == "darwin"))


def system_dir_hit(
    path: str,
    *,
    platform: str | None = None,
    env: Mapping[str, str] | None = None,
    posix_dirs: Iterable[str] = LINUX_DIRS,
    allow: Iterable[str] = (),
) -> str | None:
    platform = platform or sys.platform
    if any(a and under(path, a, platform) for a in allow):
        return None
    if platform.startswith("win"):
        candidates: Iterable[str] = windows_dirs(env)
    elif platform == "darwin":
        candidates = (*posix_dirs, *MACOS_DIRS)
    else:
        candidates = posix_dirs
    for d in candidates:
        if under(path, d, platform):
            return d
    return None
