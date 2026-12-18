#!/usr/bin/env python3
#====================================================================================
# install.py
#
# Installation script for makeNrfArduino, for Linux and Windows
# Normally started via install (Linux) or install.cmd (Windows)
#
# Installs the Adafruit nrf52 Arduino framework (BSP), the GCC compiler and the
# tools required for building, flashing and debugging.
# Everything is placed in its own installation directory.
#
# This file is part of makeNrfArduino
#
# Author: Peter Lerup
# Date: December 2026
#
#====================================================================================

import argparse
import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

WINDOWS = sys.platform == "win32"

ENV_NAME = "makeNrfArduino"
MK_NAME = ENV_NAME + ".mk"
THIS_DIR = os.path.dirname(os.path.realpath(__file__))

GCC_VERSION = "gcc-arm-none-eabi-10.3-2021.10"
GCC_URL = f"https://developer.arm.com/-/media/Files/downloads/gnu-rm/10.3-2021.10/{GCC_VERSION}-"
CMSIS_VERSION = "5.7.0"
# Adafruit bootloader with fixes for Bluetooth DFU, see the README
BL_VERSION = "0.11.0-anrf4"
BL_URL = f"https://github.com/plerup/Adafruit_nRF52_Bootloader/releases/download/{BL_VERSION}/bootloaders-{BL_VERSION}.zip"
PY_MODULES = ["adafruit-nrfutil", "pyserial", "bleak", "aioconsole", "pynrfjprog"]

# Linux: required commands and the corresponding apt packages
REQUIRED = {
    "git": "git", "make": "make", "openocd": "openocd", "ccache": "ccache",
    "st-info": "stlink-tools", "bunzip2": "bzip2", "bluetoothctl": "bluez"
}

# Windows: tools which are downloaded, (directory name, url, sha256)
XPACK_URL = "https://github.com/xpack-dev-tools"
MAKE_NAME = "xpack-windows-build-tools-4.4.1-3"
MAKE_ZIP = (f"{XPACK_URL}/windows-build-tools-xpack/releases/download/v4.4.1-3/{MAKE_NAME}-win32-x64.zip",
            "113d4dfdbbc56dc9b865c9f75d38cd0da82f0d7094187e6f7a803fe6eef1d218")
OPENOCD_NAME = "xpack-openocd-0.12.0-7"
OPENOCD_ZIP = (f"{XPACK_URL}/openocd-xpack/releases/download/v0.12.0-7/{OPENOCD_NAME}-win32-x64.zip",
               "6bfd3c97135aafef8affc9af1acf34fd0e2b9ca26044506f6abd7f95b7630052")
CCACHE_NAME = "ccache-4.14.4-windows-x86_64"
CCACHE_ZIP = (f"https://github.com/ccache/ccache/releases/download/v4.14.4/{CCACHE_NAME}.zip",
              "e3084bd3660319dd27d561edb95e33a926b11ca1617985ea50ed8a2ec24fe80e")
# Commands used by the makefile, all of them are included in Git for Windows
GIT_COMMANDS = ["sh", "find", "sed", "date", "cat", "cp", "rm", "mkdir", "touch", "which", "nproc", "printf"]

#--------------------------------------------------------------------

def error(mess):
    sys.exit(f"* Error: {mess}")

#--------------------------------------------------------------------

def info(mess):
    print(mess, flush=True)

#--------------------------------------------------------------------

def prompt(mess, default):
    if args.use_defaults:
        return default
    print(f"{mess} [{default}]: ", end="", flush=True)
    if WINDOWS:
        resp = input()
    else:
        # The standard input is not available when the script has been downloaded and piped to the shell
        with open("/dev/tty") as tty:
            resp = tty.readline()
    return resp.strip() or default

#--------------------------------------------------------------------

def run(*command, **kwargs):
    # Run command without any output unless error occurs
    res = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         universal_newlines=True, errors="replace", **kwargs)
    if res.returncode:
        print(f"** Command failed! {' '.join(command)} **\n{res.stdout}")
        sys.exit(1)
    return res.stdout

#--------------------------------------------------------------------

def remove_dir(path):
    def retry(func, name, _):
        # Files in git repos are read only, which prevents removal on Windows
        os.chmod(name, stat.S_IWRITE)
        func(name)
    if os.path.islink(path):
        os.unlink(path)
    elif os.path.exists(path):
        shutil.rmtree(path, onerror=retry)

#--------------------------------------------------------------------

def download(url, dst, sha256=None):
    curl = os.path.join(os.environ.get("SystemRoot", ""), "System32", "curl.exe")
    if WINDOWS and os.path.exists(curl):
        # Python only knows the root certificates which Windows has already fetched
        res = subprocess.run([curl, "-fsSL", "--retry", "3", "--connect-timeout", "60", "-o", dst, url])
        if res.returncode:
            error(f"Failed to download {url}")
    else:
        try:
            with urllib.request.urlopen(url, timeout=60) as resp, open(dst, "wb") as f:
                shutil.copyfileobj(resp, f, 1 << 20)
                size = resp.headers.get("Content-Length")
        except OSError as e:
            error(f"Failed to download {url}: {e}")
        if size and int(size) != os.path.getsize(dst):
            error(f"Incomplete download of {url}")
    if sha256:
        with open(dst, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != sha256:
                error(f"Wrong checksum for {url}")

#--------------------------------------------------------------------

def download_zip(url, dst_dir, sha256=None, only=None):
    # Download and unpack, possibly only the files matching a pattern
    zip_name = os.path.join(install_root, "download.zip")
    download(url, zip_name, sha256)
    with zipfile.ZipFile(zip_name) as z:
        z.extractall(dst_dir, [name for name in z.namelist() if not only or re.search(only, name)])
    os.remove(zip_name)

#--------------------------------------------------------------------

def git_version(path):
    res = subprocess.run(["git", "-c", "safe.directory=*", "-C", path, "describe", "--tags", "--always", "--dirty"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)
    return res.stdout.strip() or "Unknown"

#--------------------------------------------------------------------

def git_clone(repo, version, *options):
    # Shallow clone of a specific version of a repo
    info(f"  {repo}" + (f" ({version})" if version else ""))
    dst = os.path.join(install_root, repo.split("/")[1])
    remove_dir(dst)
    run("git", "-c", "core.longpaths=true", "clone", "-q", "--depth", "1", *(["--branch", version] if version else []), *options,
        f"https://github.com/{repo}.git", dst)
    return dst

#--------------------------------------------------------------------

def check_tools_linux():
    sudo = [] if os.geteuid() == 0 else ["sudo"]
    missing = [package for command, package in REQUIRED.items() if not shutil.which(command)]
    if missing:
        info(f"  Installing: {' '.join(missing)}")
        if sudo:
            info("  Admin rights are required for this")
        run(*sudo, "apt-get", "update")
        run(*sudo, "env", "DEBIAN_FRONTEND=noninteractive", "apt-get", "install", "-y", *missing)
    if sudo and "dialout" not in run("id", "-nG").split():
        info("  Adding user to the dialout group for serial port access (requires new login)")
        run(*sudo, "usermod", "-a", "-G", "dialout", run("id", "-un").strip())

#--------------------------------------------------------------------

def check_tools_windows():
    # Returns the directory with the Unix commands
    advice = "Install Git for Windows from https://git-scm.com or with: winget install Git.Git"
    if not shutil.which("git"):
        error(f"git was not found. {advice}")
    # <git>/mingw64/libexec/git-core
    git_root = os.path.abspath(os.path.join(run("git", "--exec-path").strip(), "..", "..", ".."))
    unix_dir = os.path.join(git_root, "usr", "bin")
    missing = [command for command in GIT_COMMANDS if not os.path.exists(os.path.join(unix_dir, command + ".exe"))]
    if missing:
        error(f"{', '.join(missing)} not found in {unix_dir}. {advice}")
    return unix_dir

#--------------------------------------------------------------------

def usable_path(path):
    # make can't handle spaces in paths and the Windows versions of the tools not all other characters
    return not re.search(r"[^A-Za-z0-9_:/\\.~+-]" if WINDOWS else r"\s", path)

#--------------------------------------------------------------------

def mk_path(path):
    return path.replace("\\", "/")

#--------------------------------------------------------------------

def install_gcc():
    gcc_dir = os.path.join(install_root, GCC_VERSION)
    if os.path.exists(os.path.join(gcc_dir, "bin", "arm-none-eabi-gcc" + (".exe" if WINDOWS else ""))) and not os.path.islink(gcc_dir):
        info("GCC is already installed")
        return
    info("Downloading and unpacking GCC...")
    for name in os.listdir(install_root):
        if name.startswith("gcc-arm-none-eabi") and (os.path.isdir(os.path.join(install_root, name))):
            remove_dir(os.path.join(install_root, name))
    if WINDOWS:
        # Moved in place when complete, an interrupted unpacking would otherwise be taken as installed
        tmp_dir = os.path.join(install_root, "gcc_tmp")
        remove_dir(tmp_dir)
        download_zip(GCC_URL + "win32.zip", tmp_dir)
        os.rename(os.path.join(tmp_dir, GCC_VERSION), gcc_dir)
        remove_dir(tmp_dir)
    else:
        tar_name = os.path.join(install_root, GCC_VERSION + ".tar.bz2")
        download(GCC_URL + "x86_64-linux.tar.bz2", tar_name)
        run("tar", "-xjf", tar_name, "-C", install_root)
        os.remove(tar_name)

#--------------------------------------------------------------------

def install_windows_tools():
    info("Downloading make, openocd and ccache...")
    # Only make is used, the archive also contains a limited shell
    remove_dir(os.path.join(install_root, MAKE_NAME))
    download_zip(MAKE_ZIP[0], install_root, MAKE_ZIP[1], r"/bin/make\.exe$")
    remove_dir(os.path.join(install_root, OPENOCD_NAME))
    download_zip(OPENOCD_ZIP[0], install_root, OPENOCD_ZIP[1])
    remove_dir(os.path.join(install_root, CCACHE_NAME))
    download_zip(CCACHE_ZIP[0], install_root, CCACHE_ZIP[1])

#--------------------------------------------------------------------

def create_commands_linux(py_exe):
    for name, is_python in (("anrfmake", 0), ("anrfpath", 0), ("anrfscan", 1), ("anrfuart", 1), ("anrfdfu", 1)):
        src = os.path.join(src_dir, "tools", name)
        dst = os.path.join(bin_dir, name)
        if os.path.lexists(dst):
            os.remove(dst)
        if is_python:
            # Needs the modules of the virtual environment
            with open(dst, "w") as f:
                f.write(f'#!/bin/sh\nexec "{py_exe}" "{src}" "$@"\n')
            os.chmod(dst, 0o755)
        else:
            os.chmod(src, 0o755)
            os.symlink(src, dst)

#--------------------------------------------------------------------

def create_commands_windows(py_exe, unix_dir):
    mk_file = mk_path(os.path.join(src_dir, MK_NAME))
    # The git command is in another directory than the Unix commands
    git_dir = os.path.abspath(os.path.join(unix_dir, "..", "..", "cmd"))
    path = ";".join((os.path.join(install_root, MAKE_NAME, "bin"), unix_dir, "%PATH%", git_dir))
    # The failing goto ends the batch file but not the line. Without it, cmd asks
    # "Terminate batch job (Y/N)?" when ctrl-C is used in the started program
    no_batch = "goto #_undefined_# 2>nul || "
    commands = {
        # The path must only be changed for make, the escaped characters are for the inner cmd
        "anrfmake": f'{no_batch}cmd /d /s /c "set "PATH={path}^"^&^& make -f {mk_file} %*"',
        "anrfpath": f"echo {mk_file}"
    }
    for name in ("anrfscan", "anrfuart", "anrfdfu"):
        commands[name] = f'{no_batch}"{py_exe}" "{os.path.join(src_dir, "tools", name)}" %*'
    for name, text in commands.items():
        # cmd reads the files with the OEM code page
        with open(os.path.join(bin_dir, name + ".cmd"), "w", newline="\r\n", encoding="oem") as f:
            f.write(f"@echo off\n{text}\n")

#--------------------------------------------------------------------

def add_to_path_windows(path):
    # Add to the path of the user, takes effect in new command windows
    import ctypes
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
        try:
            value, value_type = winreg.QueryValueEx(key, "Path")
        except FileNotFoundError:
            value, value_type = "", winreg.REG_EXPAND_SZ
        if path.lower() in [item.lower() for item in value.split(";")]:
            return
        winreg.SetValueEx(key, "Path", 0, value_type, ";".join(filter(None, (value.rstrip(";"), path))))
    HWND_BROADCAST, WM_SETTINGCHANGE, SMTO_ABORTIFHUNG = 0xFFFF, 0x1A, 2
    ctypes.windll.user32.SendMessageTimeoutW(HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment", SMTO_ABORTIFHUNG, 1000, None)
    info(f"  {path} has been added to your PATH")

#--------------------------------------------------------------------

parser = argparse.ArgumentParser(prog="install", description=f"Installation of {ENV_NAME}")
parser.add_argument("--use_defaults", action="store_true", help="No prompts, default values are used")
parser.add_argument("--global", dest="global_install", action="store_true", help="Install under /opt for all users (Linux, requires root)")
parser.add_argument("--root", help="Installation root directory")
parser.add_argument("--bin_dir", help="Directory for the command shortcuts")
parser.add_argument("--bsp", help="Tag or branch of the Adafruit BSP repo")
# Used when started from a temporary copy of the repo
parser.add_argument("--downloaded", action="store_true", help=argparse.SUPPRESS)
args = parser.parse_args()

info(f"==== Installing required tools for {ENV_NAME} ====")
home_dir = os.path.expanduser("~")
install_root = os.path.join(home_dir, "." + ENV_NAME)
bin_dir = os.path.join(home_dir, ".local", "bin")
if WINDOWS:
    if args.global_install:
        error("--global is not available on Windows")
    if not usable_path(install_root):
        install_root = os.path.join(os.environ.get("SystemDrive", "C:") + "\\", ENV_NAME + "_inst")
elif args.global_install:
    if os.geteuid() != 0:
        if args.downloaded:
            error("Global installation must be started as root, i.e. via sudo")
        os.execvp("sudo", ["sudo", sys.executable, os.path.realpath(__file__)] + sys.argv[1:])
    info("Global installation will be made")
    bin_dir = "/usr/local/bin"
    install_root = "/opt/" + ENV_NAME

if args.root:
    install_root = args.root
elif not args.global_install:
    install_root = prompt("Installation root directory", install_root)
install_root = os.path.abspath(os.path.expanduser(install_root))
if not usable_path(install_root):
    error(f"The installation path contains spaces or special characters: {install_root}. Use --root to select another one")
bsp_version = args.bsp or prompt("Adafruit BSP version, tag or branch", "master")

start_time = time.time()
info("Checking required system tools...")
unix_dir = check_tools_windows() if WINDOWS else check_tools_linux()

src_dir = THIS_DIR
if args.downloaded or args.global_install:
    # Copy the files and put the installed tools in a subdirectory
    src_dir = install_root
    install_root = os.path.join(install_root, "inst_tools")
    info(f"Copying {ENV_NAME}...")
    shutil.copytree(THIS_DIR, src_dir, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "setup.mk", "__pycache__"))
    # There is no git information in the copy, so save the version for the builds
    with open(os.path.join(src_dir, "version.txt"), "w") as f:
        f.write(git_version(THIS_DIR) + "\n")
elif not usable_path(src_dir):
    error(f"The path of {ENV_NAME} contains spaces or special characters: {src_dir}. Move it to another directory")
os.makedirs(install_root, exist_ok=True)
if WINDOWS:
    bin_dir = os.path.join(install_root, "bin")
if args.bin_dir:
    bin_dir = os.path.abspath(os.path.expanduser(args.bin_dir))

info(f"Downloading from GitHub into {install_root} ...")
git_clone("adafruit/Adafruit_nRF52_Arduino", "" if bsp_version == "master" else bsp_version,
          "--recurse-submodules", "--shallow-submodules")
# Only the header files of CMSIS are needed
cmsis_dir = git_clone("ARM-software/CMSIS_5", CMSIS_VERSION, "--filter=blob:none", "--sparse")
run("git", "-C", cmsis_dir, "sparse-checkout", "set", "CMSIS/Core/Include", "CMSIS/DSP/Include")

info(f"Downloading bootloader images ({BL_VERSION})...")
bl_dir = os.path.join(install_root, "bootloader")
remove_dir(bl_dir)
download_zip(BL_URL, bl_dir)

install_gcc()
if WINDOWS:
    install_windows_tools()

info("Installing...")
info("  Python requirements")
py_env_dir = os.path.join(install_root, "python_env")
py_bin_dir = os.path.join(py_env_dir, "Scripts" if WINDOWS else "bin")
py_exe = os.path.join(py_bin_dir, "python.exe" if WINDOWS else "python3")
run(sys.executable, "-m", "venv", py_env_dir)
run(py_exe, "-m", "pip", "-qq", "install", *PY_MODULES)
code_com = shutil.which("code")
if code_com:
    info("  VS Code extensions")
    for name, ext_id in (("Cortex-Debug", "marus25.cortex-debug"), ("C/C++", "ms-vscode.cpptools")):
        if subprocess.run([code_com, "--install-extension", ext_id], stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            info(f"  * Failed to install the {name} extension")

info(f"  Creating command line commands ({bin_dir})")
bin_present = os.path.isdir(bin_dir)
os.makedirs(bin_dir, exist_ok=True)
settings = [f"# {ENV_NAME} setup information, generated by the install script",
            f"INSTALL_ROOT = {mk_path(install_root)}"]
if WINDOWS:
    create_commands_windows(py_exe, unix_dir)
    os.makedirs(os.path.join(install_root, "tmp"), exist_ok=True)
    openocd_dir = os.path.join(install_root, OPENOCD_NAME, "bin")
    settings += [f"PYTHON = {mk_path(py_exe)}",
                 f"PATH := {mk_path(py_bin_dir)};{mk_path(openocd_dir)};{mk_path(os.path.join(install_root, CCACHE_NAME))};$(PATH)"]
else:
    create_commands_linux(py_exe)
    settings += [f"PATH := {py_bin_dir}:$(PATH)"]
with open(os.path.join(src_dir, "setup.mk"), "w", newline="\n") as f:
    f.write("\n".join(settings) + "\n")

in_path = os.path.normcase(bin_dir) in [os.path.normcase(item) for item in os.environ["PATH"].split(os.pathsep)]
if WINDOWS and not args.bin_dir:
    add_to_path_windows(bin_dir)

info("\n==== Installation completed ====")
used_time = int(time.time() - start_time)
info(f"Used time: {used_time // 60:02d}:{used_time % 60:02d}")
info("Test with: anrfmake DEMO=1")
if not shutil.which("nrfjprog"):
    info("Note: Segger J-Link probes require the Nordic command line tools (nrfjprog) or openocd.")
    info("      nrfjprog was not found, openocd will be used.")
if not in_path:
    if WINDOWS and not args.bin_dir:
        info("Open a new command window to enable the anrf commands")
    elif not WINDOWS and not bin_present and not args.bin_dir:
        info('Run "source ~/.profile" or log in again to enable the anrf commands in this command window')
    else:
        info(f"Note: {bin_dir} is not in PATH")
