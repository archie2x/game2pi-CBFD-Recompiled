#!/bin/sh
# install.sh: copy build/stage and the title files into the title folder on the
# Pi. Saves are not touched. The previous executable is kept as
# ConkerRecomp.previous. On the first install the ROM is copied into original/
# from /srv/ROMs/orig/n64 (checked against the US release's SHA-1).
# Also installs the Pegasus entry (titles/conker/pegasus*.txt) and any art of
# our own (titles/conker/art/).
# Settings from ~/.config/game2pi/local.mk (or $GAME2PI_CONFIG): PI_HOST.
set -eu
cd "$(dirname "$0")/.."
cfg=${GAME2PI_CONFIG:-$HOME/.config/game2pi/local.mk}
[ -f "$cfg" ] && . "$cfg"
host=${PI_HOST:-game2pi}
dest=/srv/GAMES/Conker.game
title=titles/conker
[ -f build/stage/ConkerRecomp ] || { echo "install.sh: nothing staged; run make build" >&2; exit 1; }
if ssh "$host" pgrep -x ConkerRecomp >/dev/null; then
    echo "install.sh: the game is running on $host; quit it first" >&2; exit 1
fi
# The ROM's name has an apostrophe, so the remote script gets its paths as
# arguments rather than inside quotes.
ssh "$host" sh -s -- "$dest" <<'REMOTE'
set -e
dest=$1
name="Conker's Bad Fur Day (USA).z64"
mkdir -p "$dest/original"
cd "$dest"
[ ! -f ConkerRecomp ] || cp -p ConkerRecomp ConkerRecomp.previous
if [ ! -f "original/$name" ]; then
    rom="/srv/ROMs/orig/n64/$name"
    [ "$(sha1sum "$rom" | cut -d' ' -f1)" = 4cbadd3c4e0729dec46af64ad018050eada4f47a ] ||
        { echo "install.sh: $rom is missing or not the US release" >&2; exit 1; }
    cp "$rom" original/
fi
REMOTE
# assets/ is complete in the stage, so --delete only drops files the new build
# no longer has.
rsync -rlt --delete --chmod=Dg+s,ug+rwx,o+rx,Fug+rw,o+r build/stage/assets "$host:$dest/"
rsync -lt --chmod=ug+rwx,o+rx build/stage/ConkerRecomp "$host:$dest/"
rsync -lt --chmod=ug+rw,o+r build/stage/LICENSE build/stage/SOURCE.txt "$title/TODO.md" "$host:$dest/"
rsync -lt --chmod=ug+rw,o+r "$title/launch.sh" "$host:$dest/Conker.game"
ssh "$host" "cd $dest && sha256sum ConkerRecomp | cut -c1-8 && tail -1 SOURCE.txt"

# Pegasus (the game2pi account's Flatpak, written over ssh as game2pi): the
# entry and the manual's entry. Its art was copied from ES-DE once, when the
# title moved to game2pi; art of our own in $title/art/ (named as Pegasus
# names it: boxFront.png, logo.png, ...) replaces it.
meta=.var/app/org.pegasus_frontend.Pegasus/config/pegasus-frontend/metafiles
rsync -t --chmod=u=rw,go=r "$title/pegasus.txt" "game2pi@$host:$meta/Conker.metadata.pegasus.txt"
rsync -t --chmod=u=rw,go=r "$title/pegasus-manual.txt" "game2pi@$host:$meta/Conker-manual.metadata.pegasus.txt"
if [ -d "$title/art" ]; then
    rsync -rt --chmod=Du=rwx,go=rx,Fu=rw,go=r "$title/art/" "game2pi@$host:$meta/media/Conker/"
fi
echo "Pegasus: restart it to pick up changes"
