#!/bin/sh
# Fetches and builds the two outside tools this study leans on (neither is copied here):
#   Genesis Plus GX (Mega Drive emulator, non-commercial licence), built with its CPU hooks
#   Musashi (68000 disassembler, MIT)
set -e
here=$(cd "$(dirname "$0")" && pwd); v=${VENDOR:-$HOME/vendor}; mkdir -p "$v" "$here/../build"
g=$v/Genesis-Plus-GX; m=$v/Musashi
[ -d "$g" ] || git clone --depth 1 https://github.com/ekeeke/Genesis-Plus-GX "$g"
[ -d "$m" ] || git clone --depth 1 https://github.com/kstenerud/Musashi "$m"
grep -q -- -fcommon "$g/.hooked" 2>/dev/null || { make -C "$g" -f Makefile.libretro clean >/dev/null; echo -fcommon > "$g/.hooked"; }
make -C "$g" -f Makefile.libretro HOOK_CPU=1 CC="cc -fcommon" -j"$(nproc)" >"$here/../build/core.log" 2>&1
objs=$(grep -o '\./[^ ]*\.o' "$here/../build/core.log" | sort -u)
[ -n "$objs" ] || objs=$(cd "$g" && find core libretro -name '*.o')
cd "$g"
cc -O2 -fPIC -fcommon -DHOOK_CPU -DLSB_FIRST -Icore -Icore/debug -Icore/m68k -c "$here/trace.c" -o trace.o
cc -shared -o "$here/../build/md.so" $objs trace.o -lm
cd "$m"; [ -f m68kops.h ] || { cc -O2 -o m68kmake m68kmake.c; ./m68kmake >/dev/null; }
cc -O2 -shared -fPIC -I. -o "$here/../build/m68kdis.so" "$here/dis.c" m68kdasm.c
echo ok
