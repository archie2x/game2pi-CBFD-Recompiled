# Conker's Bad Fur Day: Conker: Recompiled, a native ARM64 port of the N64 game
# (static recompilation, not emulated). Run by game2pi-launcher from inside
# this folder.
#
#   ConkerRecomp      the game, built by game2pi-CBFD-Recompiled (make build)
#   assets/           its menus, fonts and icons
#   original/         the US ROM; the game reads its data from it at run time
#   mods/             mods for every player (the HD texture pack), put there by hand
#
# Settings and saves go to $SAVES (APP_FOLDER_PATH). The game looks for its
# validated copy of the ROM there as conker.n64.us.1.0.z64, a link to
# original/, and for its mods as mods/, a link to mods/ here; which are enabled
# is in $SAVES/mods.json. A player's own real mods folder is left alone.
# The game asks before quitting, so one press of Star is enough.
export APP_FOLDER_PATH="$SAVES"
ln -sfn "$PWD/original/Conker's Bad Fur Day (USA).z64" "$SAVES/conker.n64.us.1.0.z64"
[ -d "$SAVES/mods" ] && [ ! -L "$SAVES/mods" ] || ln -sfn "$PWD/mods" "$SAVES/mods"
exec game2pi-quit-on-star 1 ./ConkerRecomp
