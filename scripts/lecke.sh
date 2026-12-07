#!/bin/bash
# lecke.sh <eredmeny-fajl> <cel.json>   — a PDF-export eredmenyebol titkositott leckefajl
set -e
ER="$1"; CEL="$2"
M=$(mktemp -d)
python3 -I -c "
import json,base64,re,io,sys
s=io.open(sys.argv[1],encoding='utf-8').read()
m=re.search(r'\"bytes_b64\"\s*:\s*\"([^\"]+)\"', s)
open(sys.argv[2],'wb').write(base64.b64decode(m.group(1)))
" "$ER" "$M/d.pdf"
pdftohtml -xml -i -enc UTF-8 "$M/d.pdf" "$M/x" >/dev/null 2>&1
python3 -I /home/claude/ikana/scripts/pdfbol.py "$M/x.xml" "$M/nyers.html"
python3 -I /home/claude/ikana/scripts/leckekeszit.py "$M/nyers.html" "$M/lecke.html"
python3 -I /home/claude/ikana/scripts/titkosit.py "$M/lecke.html" "$(cat /tmp/jelszo.txt)" > "/home/claude/ikana/zart/$CEL"
echo "   -> zart/$CEL  ($(wc -c < "/home/claude/ikana/zart/$CEL") bajt)"
rm -rf "$M"
