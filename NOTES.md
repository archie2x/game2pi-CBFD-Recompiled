# Notes

History, newest last. The first two sections were moved from gamepi's
docs/notes.md; paths in them (scripts/, patches/, build/conker) are gamepi's
and now live under build/old-gamepi/.

## First cross-build, 2026-11-26

Built sciaschi/CBFD-Recompiled at d5818e0fcd23803ad0fac6a46e439c5da3255696
with native Mac host tools and the existing Linux ARM64 Clang/LLD sysroot.
Only host shader-tool selection needed cross patches; all generated output
is under build/conker. Installed one N64 custom launcher and moved the scanned
original to /srv/ROMs/orig/n64. Fullscreen and start-directly are enabled.
Timed Vulkan test exited 0 after 20 seconds/1129 VIs, then ES-DE launched it
normally. Binary SHA-256: a64a727ef5b02540c5d381dfaa9164da29d68ff83c93d8f4c40ccda60643e357.

## HD textures, 2026-11-30

Installed GameBeast92's v2601 texture pack for native Conker. The mods folder
was empty before installation. Downloaded the 931,500,336-byte
`CONKER.BFD_HIRESTEXTURES.htc` directly to the Pi and verified its release
SHA-256 `a2efe084aa702e88e063108f2843ab5ea95a1336acd80c48f425c88636644e53`.
The archive is retained under
`~/.local/share/gamepi/conker/texture-packs/v2601/` with an installation record.

Conker's supplied Python converter at revision
`d5818e0fcd23803ad0fac6a46e439c5da3255696` produced 1,117 PNGs plus `rt64.json`
and `mod.json` in the existing Conker config's
`mods/CONKER.BFD_HIRESTEXTURES/` directory. Validated the PNG headers and Rice
auto-path configuration. Enabled ID `gamebeast92_conker_4k_v2601` in
`mods.json` and selected it in `graphics.json`, with Conker closed.
Converter SHA-256:
`ddced5d485a9e32bc9ee3763f94d4608a71a42f561a7a93c9a533fb3f0562823`.

SSH verification launches used an incorrect display environment and hung
before rendering. The final test retained Conker's single-instance lock,
causing my ES-DE launch to return immediately. Stopped the owned test
and verified the lock was free; I retried through ES-DE and confirmed
"it works, all good". No executable, source or resolution changes were made
for the texture installation. Textures remain Pi-local.

## Moved to the game2pi layout, 2026-12-04

Upstream (sciaschi/CBFD-Recompiled, default branch master) is at d5818e0,
v0.1.7. Its Linux release is x86-64 only, so it is built here. Fork
archie2x-upstream/CBFD-Recompiled:
- master = upstream master.
- build/host-dxc (456cadf): the HOST_DXC override in host/CMakeLists.txt, and
  for rt64 inside upstream's recomp/rt64.patch, whose CMakeLists.txt section
  now carries both upstream's change and ours.
- game2pi (2435168) = master + merge of build/host-dxc.
The fork also holds upstream's many work branches, copied when it was made.

The title folder is /srv/GAMES/Conker.game (no apostrophe in paths; Pegasus
shows the full name). The launcher sets APP_FOLDER_PATH=$SAVES and links the
ROM there as conker.n64.us.1.0.z64. The launcher's ROM-version switch copies a
ROM over that file, which would write through the link into original/; it is
not used.

One-off: ~/.config/ConkerRecompiled was copied to ~/.local/share/game2pi/Conker
(settings, saves, achievements, the 830 MB texture pack in mods/), without its
two ROM copies (conker.n64.us.1.0.z64 and rom_versions/). The old folder is
untouched. Art copied into Pegasus once from the ES-DE scrape.
Build d4eaeb66 installed; not yet started on this layout.

## Mods in the title folder, 2026-12-04

The texture pack (CONKER.BFD_HIRESTEXTURES, 830 MB) had been copied into
game2pi's $SAVES/mods with the settings. It is game data for every player, so
it moved to /srv/GAMES/Conker.game/mods, and the launcher links $SAVES/mods
there. mods.json (which are enabled), settings and saves stay in $SAVES. A
link to the whole folder rather than hard links per file, so a mod dropped
into the title folder reaches every player.
