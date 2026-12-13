# Adapted from Hector-xue/IvyeaOps PR 180 (1339efd).

from __future__ import annotations

import pytest

from app.core.system_paths import system_dir_hit, windows_dirs

WIN_ENV = {
    "SystemRoot": r"C:\Windows",
    "ProgramFiles": r"C:\Program Files",
    "ProgramFiles(x86)": r"C:\Program Files (x86)",
    "ProgramData": r"C:\ProgramData",
    "SystemDrive": "C:",
}


@pytest.mark.parametrize("p", ["/etc", "/etc/passwd", "/proc/self", "/usr/bin", "/var/log/x", "/run", "/lib64/a"])
def test_linux_system_dirs_are_hit(p):
    assert system_dir_hit(p, platform="linux")


@pytest.mark.parametrize(
    "p",
    [
        "/root/proj",
        "/home/u/x",
        "/opt/app",
        "/tmp/a",
        "/var/tmp/b",
        "/binaries",
        "/runner/x",
        "/etcetera",
        "/usrdata",
        "/libs",
    ],
)
def test_linux_ordinary_dirs_pass(p):
    assert system_dir_hit(p, platform="linux") is None


@pytest.mark.parametrize(
    "p",
    [
        "/private/etc/hosts",
        "/private/var/log/system.log",
        "/System/Library/x",
        "/system/library/x",
        "/Library/LaunchDaemons/a.plist",
        "/etc/hosts",
        "/usr/bin",
    ],
)
def test_macos_system_dirs_are_hit(p):
    assert system_dir_hit(p, platform="darwin")


@pytest.mark.parametrize(
    "p",
    [
        "/Users/u/Library/Application Support/x",
        "/Users/u/proj",
        "/private/var/folders/ab/T/x",
        "/private/tmp/x",
        "/Volumes/Data/p",
    ],
)
def test_macos_ordinary_dirs_pass(p):
    assert system_dir_hit(p, platform="darwin") is None


@pytest.mark.parametrize(
    "p",
    [
        r"C:\Windows",
        r"C:\Windows\System32\drivers\etc\hosts",
        r"c:\windows\x",
        "C:/Windows/System32",
        r"\\?\C:\Windows\System32",
        r"C:\Program Files\App",
        r"C:\Program Files (x86)\App",
        r"C:\ProgramData\x",
        r"C:\$Recycle.Bin\S-1",
        r"C:\System Volume Information",
    ],
)
def test_windows_system_dirs_are_hit(p):
    assert system_dir_hit(p, platform="win32", env=WIN_ENV)


@pytest.mark.parametrize(
    "p",
    [
        r"C:\Users\u\proj",
        r"D:\work\proj",
        r"C:\WindowsApps-like\x",
        r"C:\Program Filesx\y",
        r"D:\Windows\x",
        "C:/Users/u/Desktop",
    ],
)
def test_windows_ordinary_dirs_pass(p):
    assert system_dir_hit(p, platform="win32", env=WIN_ENV) is None


def test_windows_follows_env_when_installed_elsewhere():
    env = {**WIN_ENV, "SystemRoot": r"D:\WINNT", "SystemDrive": "D:"}
    assert system_dir_hit(r"D:\WINNT\system32", platform="win32", env=env)
    assert system_dir_hit(r"D:\Recovery\x", platform="win32", env=env)


def test_windows_dirs_have_defaults_without_env():
    dirs = windows_dirs({})
    assert r"C:\Windows" in dirs and r"C:\Program Files" in dirs and r"C:\ProgramData" in dirs


def test_allow_exempts_the_app_own_dirs_only():
    root = r"C:\Program Files\IvyeaOps"
    assert system_dir_hit(root + r"\data\x.db", platform="win32", env=WIN_ENV, allow=[root]) is None
    assert system_dir_hit(r"C:\Program Files\Other", platform="win32", env=WIN_ENV, allow=[root])
    assert system_dir_hit("/usr/local/ivyea-ops/data", platform="linux", allow=["/usr/local/ivyea-ops"]) is None
    assert system_dir_hit("/usr/local/bin", platform="linux", allow=["/usr/local/ivyea-ops"])


def test_custom_posix_list_still_gets_macos_dirs():
    assert system_dir_hit("/etc/x", platform="linux", posix_dirs=()) is None
    assert system_dir_hit("/System/x", platform="darwin", posix_dirs=())
