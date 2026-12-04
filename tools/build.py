#!/usr/bin/env python3
"""Cross-build Conker: Recompiled for the Pi on the Mac, and stage it.

Builds whatever source/ has checked out (normally the fork's game2pi branch).
The game code is recompiled from your own US ROM at build time: pass --rom
once, or set CONKER_ROM; it is copied to build/rom/conker.z64. N64Recomp,
RSPRecomp and rt64's file_to_c are built for the Mac; the game is compiled by
Homebrew Clang against the Pi's sysroot (GAME2PI_TOOLCHAIN), with the Mac build
of DXC as shader compiler (HOST_DXC, branch build/host-dxc).

Upstream patches its submodules at build time (recomp/*.patch); so does this
script. Upstream writes generated C beside its inputs, so the build runs in
build/work, which links to source/, and all output stays under build/.

Output: build/stage/{ConkerRecomp, assets/, LICENSE, SOURCE.txt}.
Settings (environment or ~/.config/game2pi/local.mk): GAME2PI_TOOLCHAIN, CONKER_ROM.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
BUILD = ROOT / "build"
WORK = BUILD / "work"
HOST = BUILD / "host-tools"
STAGE = BUILD / "stage"
ROM = BUILD / "rom/conker.z64"
ROM_SHA1 = "4cbadd3c4e0729dec46af64ad018050eada4f47a"
LLVM = Path("/opt/homebrew/opt/llvm/bin")
SUBMODULE_PATCHES = [("tools/N64Recomp", "n64recomp.patch"),
                     ("tools/N64ModernRuntime", "n64modernruntime.patch"),
                     ("tools/rt64", "rt64.patch"),
                     ("tools/RecompFrontend", "recompfrontend.patch"),
                     ("tools/RecompFrontend/recompui/lib/RmlUi", "rmlui.patch")]


def setting(name):
    if os.environ.get(name):
        return os.environ[name]
    config = Path(os.environ.get("GAME2PI_CONFIG", Path.home() / ".config/game2pi/local.mk"))
    for line in config.read_text().splitlines() if config.exists() else ():
        key, sep, value = line.partition("=")
        if sep and key.strip() == name:
            return value.strip()
    return None


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--rom", type=Path, default=setting("CONKER_ROM"),
                    help="Conker's Bad Fur Day (USA) .z64; needed once")
parser.add_argument("--jobs", type=int, default=8)
args = parser.parse_args()
toolchain = setting("GAME2PI_TOOLCHAIN")
if not toolchain:
    parser.error("set GAME2PI_TOOLCHAIN (see --help)")
SYSROOT = Path(toolchain).resolve().parents[1] / "sysroot"


def run(*command, **kwargs):
    print("Running:", " ".join(map(str, command)), flush=True)
    return subprocess.run([str(part) for part in command], check=True, **kwargs)


def sha1(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha1").hexdigest()


def apply_patch(directory, patch):
    def check(*flags):
        return subprocess.run(["git", "apply", "--check", *flags, str(patch)], cwd=directory,
                              capture_output=True).returncode == 0
    if check("--reverse"):
        return
    if not check():
        raise SystemExit(f"{patch} neither applies nor is applied in {directory}; reset that "
                         "submodule (git checkout . && git clean -fd in it)")
    run("git", "apply", patch, cwd=directory)


def link(target, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink():
        if destination.resolve() == target.resolve():
            return
        destination.unlink()
    elif destination.exists():
        raise SystemExit(f"{destination} should be a link the build made; move it away")
    destination.symlink_to(target)


if not (SYSROOT / "usr/include/SDL2/SDL.h").exists():
    parser.error("the toolchain's sysroot is missing; extract it first (gamepi toolchain/README.md)")
if subprocess.check_output(["git", "-C", SOURCE, "status", "--porcelain", "--untracked-files=no",
                            "--ignore-submodules=dirty"], text=True).strip():
    parser.error("source/ has uncommitted changes; commit them on a branch first")
if not ROM.exists():
    if not args.rom:
        parser.error("pass --rom on the first build")
    if sha1(args.rom) != ROM_SHA1:
        parser.error("the ROM is not the supported US release (SHA-1 mismatch)")
    ROM.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.rom, ROM)

deps = ("tools/N64Recomp", "tools/N64ModernRuntime", "tools/rt64", "tools/RecompFrontend")
run("git", "-C", SOURCE, "submodule", "update", "--init", "--recursive", *deps)
for directory, patch in SUBMODULE_PATCHES:
    apply_patch(SOURCE / directory, SOURCE / "recomp" / patch)

# The workspace: links to the source, so generated files land under build/.
for name in ("tools", "conker.toml"):
    link(SOURCE / name, WORK / name)
(WORK / "host").mkdir(parents=True, exist_ok=True)
for item in (SOURCE / "host").iterdir():
    link(item, WORK / "host" / item.name)
for item in (SOURCE / "recomp").iterdir():
    if item.is_file():
        link(item, WORK / "recomp" / item.name)
link(ROM, WORK / "conker/baserom.us.z64")

run("cmake", "-S", SOURCE / "tools/N64Recomp", "-B", HOST / "recompiler", "-G", "Ninja",
    "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_C_COMPILER=/usr/bin/clang",
    "-DCMAKE_CXX_COMPILER=/usr/bin/clang++")
run("cmake", "--build", HOST / "recompiler", "--target", "N64RecompCLI", "RSPRecomp",
    "--parallel", args.jobs)
run(sys.executable, WORK / "recomp/recompile.py", "--bin", HOST / "recompiler")
run("/usr/bin/clang++", "-O2", "-std=c++17", SOURCE / "tools/rt64/src/tools/file_to_c/file_to_c.cpp",
    "-o", HOST / "file_to_c")
runner = HOST / "run-host-tool"
runner.write_text(f'#!/bin/sh\n# Run the Mac build of the target tool CMake asks for.\n'
                  f'tool="{HOST}/$(basename "$1")"\nshift\nexec "$tool" "$@"\n')
runner.chmod(0o755)
dxc = SOURCE / "tools/rt64/src/contrib/dxc"
run("cmake", "-S", WORK / "host", "-B", BUILD / "cmake", "-G", "Ninja",
    f"-DCMAKE_TOOLCHAIN_FILE={toolchain}", "-DCMAKE_BUILD_TYPE=Release",
    f"-DCMAKE_CROSSCOMPILING_EMULATOR={runner}",
    f"-DHOST_DXC=DYLD_LIBRARY_PATH={dxc}/lib/arm64;{dxc}/bin/arm64/dxc-macos")
run("cmake", "--build", BUILD / "cmake", "--target", "ConkerRecomp", "--parallel", args.jobs)

shutil.rmtree(STAGE, ignore_errors=True)
STAGE.mkdir(parents=True)
run(LLVM / "llvm-strip", "--strip-debug", "-o", STAGE / "ConkerRecomp", BUILD / "cmake/ConkerRecomp")
shutil.copytree(SOURCE / "host/assets", STAGE / "assets")
shutil.copyfile(SOURCE / "LICENSE", STAGE / "LICENSE")
head = subprocess.check_output(["git", "-C", SOURCE, "rev-parse", "HEAD"], text=True).strip()
(STAGE / "SOURCE.txt").write_text(f"https://github.com/archie2x-upstream/CBFD-Recompiled\ngame2pi {head}\n")
print("Staged:", STAGE)
