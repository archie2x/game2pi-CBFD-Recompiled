# game2pi-CBFD-Recompiled

Builds Conker's Bad Fur Day for game2pi, a Raspberry Pi 5 (8 GB, Raspberry Pi
OS, arm64, AMD GPU over PCIe, Vulkan) running Pegasus. The game is
sciaschi/CBFD-Recompiled (Conker: Recompiled), an N64: Recompiled port (the
game's code statically recompiled to C, rendered by RT64). It reads the US ROM
at run time. Nothing is emulated.

## State (2026-12-04)

- `source/` is a submodule pointing to archie2x-upstream/CBFD-Recompiled,
  branch game2pi: upstream master (v0.1.7) plus build/host-dxc, which lets a
  cross build use a shader compiler that runs on the build machine. Not
  proposed upstream.
- Upstream's Linux release is x86-64 only; that is why this is built here.
- Played under the old ES-DE session with GameBeast92's 4K texture pack. This
  layout's build is installed but not yet started.

## Build and install

- `make build` cross-builds source/ (the project must be clean; its submodules
  are patched by the build, as upstream's setup does) with Homebrew Clang
  against the sysroot from GAME2PI_TOOLCHAIN in ~/.config/game2pi/local.mk.
  The game code is recompiled from the US ROM: --rom or CONKER_ROM once; it is
  copied to build/rom/conker.z64. Never commit anything from the ROM.
  Output: build/stage.
- `make install` copies the stage, the launcher (as `Conker.game`) and
  TODO.md to `/srv/GAMES/Conker.game` on PI_HOST. On the first install it
  copies the ROM from /srv/ROMs/orig/n64 into original/. The previous
  executable is kept as ConkerRecomp.previous. Saves are untouched.
- `make install` also installs the Pegasus entry (titles/conker/pegasus.txt
  and pegasus-manual.txt) over ssh as the game2pi user. Pegasus's art was
  copied once from the ES-DE scrape; art of our own in titles/conker/art/
  (Pegasus names: boxFront.png, logo.png, ...) replaces it.
- The launcher sets APP_FOLDER_PATH=$SAVES (settings, saves, mods.json) and
  links the ROM there as conker.n64.us.1.0.z64 and $SAVES/mods to the title
  folder's mods/, which holds GameBeast92's 4K texture pack for every player.
  mods/ is put there by hand and make install leaves it alone.
- build/old-gamepi/ has gamepi's earlier scripts and build output. Reference only.

## Rules

- No patches of our own. Source changes are commits on a topic branch of the
  fork, merged into game2pi. (Upstream's recomp/*.patch are upstream's way of
  changing its submodules; a topic branch may change them.)
- No sudo in scripts.
- I test a build before fixes for it are pushed.
- No private information in the repo.
- Commit messages: plain English, short, no Co-Authored-By lines.
- History goes in NOTES.md, newest last.
