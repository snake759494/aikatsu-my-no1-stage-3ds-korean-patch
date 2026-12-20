#!/bin/bash
set -e
cd "D:/3ds/아이카츠_마이넘버원스테이지/_work"
T=tools/3dstool/3dstool.exe
OUTROM="${1:-../Aikatsu! My No.1 Stage! (Korean).3ds}"
python scripts/sync_rb.py
$T -cvtf romfs _rb/romfs.bin --romfs-dir _rb/romfs >/dev/null
$T -cvtf cxi _rb/p0.cxi --not-encrypt --header ncchheader.bin --exh exh.bin --plain plain.bin --logo logo.bin --exefs $( [ -f out_exefs.bin ] && echo out_exefs.bin || echo exefs.bin ) --romfs _rb/romfs.bin >/dev/null
$T -cvt017f cci _rb/p0.cxi p1.cfa p7.cfa "$OUTROM" --header ncsdheader.bin >/dev/null
rm -f _rb/romfs.bin _rb/p0.cxi
ls -la "$OUTROM"
