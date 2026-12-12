#!/bin/sh
# Fails if the repository holds something that looks like Apple's files:
# CONTRIBUTING.md says why. A picture is only allowed if it is listed in
# tools/own-pictures.txt (made for this repository).
cd "$(dirname "$0")/.." || exit 1
bad=0
for f in $(git ls-files); do
    case "$f" in
    *.icns | *.car | *.dmg | *.iso | *.ttc | *.dfont | *.ttf | *.otf | *.aif | *.aiff | *.caf | apple-art/* | */apple-art/* | fonts/*)
        echo "not allowed: $f"; bad=1 ;;
    *.png | *.jpg | *.jpeg | *.pdf | *.tiff)
        grep -qxF "$f" tools/own-pictures.txt 2>/dev/null || { echo "picture not listed in tools/own-pictures.txt: $f"; bad=1; } ;;
    esac
done
exit $bad
