#!/usr/bin/env python3
#====================================================================================
# vscode.py
#
# Generates Visual Studio Code properties, task and launch config files
# based on compile command line content and then starts VS Code.
# Existing configurations with other names are kept, as well as
# other settings and extension recommendations.
#
# Usage: vscode.py [options] -- compiler_path compiler_flags...
#
# This file is part of makeNrfArduino
#
# Copyright (c) 2021-2026 Peter Lerup. All rights reserved.
#
#====================================================================================

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys

CONFIG_DIR_NAME = ".vscode"

def find_dir_upwards(match, start):
    home = os.path.expanduser("~")
    path = os.path.abspath(start)
    while path not in (os.path.dirname(path), home):
        test = os.path.join(path, match)
        if os.path.exists(test):
            return test
        path = os.path.dirname(path)
    return os.path.join(os.path.abspath(start), match)

#--------------------------------------------------------------------

def with_home_var(item):
    # Make the generated files independent of the actual user
    home = os.path.expanduser("~")
    text = json.dumps(item)
    if sys.platform == "win32":
        for form in (json.dumps(home)[1:-1], home.replace("\\", "/")):
            text = text.replace(form, "${env:USERPROFILE}")
    else:
        text = text.replace(home, "${env:HOME}")
    return json.loads(text)

#--------------------------------------------------------------------

def insert_or_replace(file_name, default, item, list_name, match, keep=None):
    data = default
    try:
        with open(file_name) as f:
            data = json.load(f)
    except FileNotFoundError:
        pass
    except json.JSONDecodeError:
        backup = file_name + ".bak"
        shutil.copyfile(file_name, backup)
        print(f"* Unable to parse {file_name}, replaced. Previous content saved as {backup}")
    item = with_home_var(item)
    items = data.setdefault(list_name, [])
    for ind, existing in enumerate(items):
        if existing.get(match) == item[match]:
            if keep and keep in existing:
                item[keep] = existing[keep]
            items[ind] = item
            break
    else:
        items.append(item)
    with open(file_name, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

#--------------------------------------------------------------------

def update_json(file_name, update):
    # Let "update" change the content of the file, other content is kept
    data = {}
    try:
        with open(file_name) as f:
            data = json.load(f)
    except FileNotFoundError:
        pass
    except json.JSONDecodeError:
        print(f"* Unable to parse {file_name}, not changed")
        return
    update(data)
    with open(file_name, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

#--------------------------------------------------------------------

EXTENSIONS = ("marus25.cortex-debug", "ms-vscode.cpptools")

parser = argparse.ArgumentParser(description="Generate Visual Studio Code configuration")
parser.add_argument("-n", dest="name", default="Linux", help="Configuration name")
parser.add_argument("-m", dest="make_com", default="anrfmake", help="Make command")
parser.add_argument("-w", dest="workspace_dir", default="", help="Workspace directory")
parser.add_argument("-p", dest="proj_file", default="", help="Workspace file")
parser.add_argument("-d", dest="cwd", default=os.getcwd(), help="Build directory")
parser.add_argument("-i", dest="includes", default="", help="Additional include directories")
parser.add_argument("-o", dest="exec_path", default="", help="Executable (elf) path")
parser.add_argument("-b", dest="dbg_int", default="stlink", help="Debug interface (openocd interface name)")
parser.add_argument("-s", dest="segger_tool", default="", help="Tool used for J-Link, nrfjprog or openocd")
parser.add_argument("-x", dest="no_launch", action="store_true", help="Don't start VS Code")
parser.add_argument("compile", nargs=argparse.REMAINDER, help="Compiler path and command line")
args = parser.parse_args()

compile_args = [arg for arg in args.compile if arg != "--"]
if compile_args and compile_args[0] == "ccache":
    compile_args.pop(0)
if not compile_args:
    sys.exit("* No compiler command line specified")
comp_path = compile_args.pop(0)
toolchain_path = os.path.dirname(comp_path) + "/"

workspace_dir = args.workspace_dir or os.path.dirname(find_dir_upwards(CONFIG_DIR_NAME, args.cwd))
proj_file = args.proj_file or next(iter(sorted(glob.glob(f"{workspace_dir}/*.code-workspace"))), "")
config_dir = os.path.join(workspace_dir, CONFIG_DIR_NAME)
os.makedirs(config_dir, exist_ok=True)
print(f"Generating VS Code config files in {config_dir} ...")

# == C & C++ configuration, built from command line defines and includes
defines = []
includes = []
while compile_args:
    arg = compile_args.pop(0)
    if arg.startswith("@") and os.path.exists(arg[1:]):
        # File with further arguments
        with open(arg[1:]) as f:
            compile_args[:0] = f.read().split()
        continue
    if arg in ("-D", "-I") and compile_args:
        arg += compile_args.pop(0)
    if arg.startswith("-D"):
        defines.append(arg[2:])
    elif arg.startswith("-I") and os.path.exists(arg[2:]):
        path = os.path.abspath(arg[2:])
        if path not in includes:
            includes.append(path)
includes += args.includes.split()

insert_or_replace(f"{config_dir}/c_cpp_properties.json", {"version": 4, "configurations": []},
                  {
                      "name": args.name,
                      "includePath": includes,
                      "defines": defines,
                      "compilerPath": comp_path,
                      "cStandard": "gnu11",
                      "cppStandard": "gnu++11",
                      "intelliSenseMode": "gcc-arm"
                  }, "configurations", "name")

# == Build tasks
task_file_name = f"{config_dir}/tasks.json"
for label, make_args in (("Build", ""),
                         ("Build Debug", "DEBUG=1"),
                         ("Rebuild", "rebuild"),
                         ("Clean", "clean"),
                         ("Flash", "flash"),
                         ("Flash serial", "flash_ada"),
                         ("Build Flash Debug", "DEBUG=1 build_flash")):
    insert_or_replace(task_file_name, {"version": "2.0.0", "tasks": []},
                      {
                          "label": f"{args.name}:{label}",
                          "type": "shell",
                          "command": f"{args.make_com} {make_args}".strip(),
                          "options": {"cwd": args.cwd},
                          "problemMatcher": ["$gcc"],
                          "group": "build"
                      }, "tasks", "label", "group")

# == Debug launcher
# The gdb server of Segger is used for a J-Link when the Segger software is installed, otherwise openocd
launch_server = {"servertype": "jlink"}
if args.dbg_int != "jlink" or args.segger_tool != "nrfjprog":
    tools_dir = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
    # J-Link and CMSIS-DAP need SWD selected, which is done in config files of their own
    swd_files = {"jlink": "jlink_swd.cfg", "cmsis-dap": "cmsis_dap_swd.cfg"}
    interface = f"{tools_dir}/{swd_files[args.dbg_int]}" if args.dbg_int in swd_files else f"interface/{args.dbg_int}.cfg"
    launch_server = {"servertype": "openocd", "configFiles": [interface, "target/nrf52.cfg"]}
    openocd_path = shutil.which("openocd")
    if openocd_path:
        launch_server["serverpath"] = openocd_path.replace("\\", "/")
insert_or_replace(f"{config_dir}/launch.json", {"version": "0.2.0", "configurations": []},
                  {
                      "name": args.name,
                      "cwd": args.cwd,
                      "executable": args.exec_path,
                      "armToolchainPath": toolchain_path,
                      "request": "launch",
                      "type": "cortex-debug",
                      "runToEntryPoint": "setup",
                      **launch_server,
                      "device": "nrf52",
                      "interface": "swd",
                      "preLaunchTask": f"{args.name}:Build Flash Debug"
                  }, "configurations", "name")

# == Workspace settings and wanted extensions
# The build and flash before a debug session takes time, don't show "Waiting for preLaunchTask"
update_json(f"{config_dir}/settings.json", lambda data: data.update({"debug.hideSlowPreLaunchWarning": True}))
def add_extensions(data):
    wanted = data.setdefault("recommendations", [])
    wanted += [name for name in EXTENSIONS if name not in wanted]
update_json(f"{config_dir}/extensions.json", add_extensions)

if args.no_launch:
    sys.exit(0)
code_com = shutil.which("code")
if not code_com:
    sys.exit("* VS Code (code) was not found in the path, not started")

# Launch Visual Studio Code
target = proj_file or workspace_dir
print(f"Starting VS Code - {target} ...")
# Remove all MAKE variables to avoid conflict when building inside VS Code
env = {name: value for name, value in os.environ.items() if not name.startswith("MAKE")}
subprocess.run([code_com, target], env=env)
