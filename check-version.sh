#!/bin/sh
# Compare the local version with the live one. Usage: ./check-version.sh https://example.web.app
[ -n "$1" ] || { echo "Usage: $0 <live address>"; exit 2; }
v() { sed -n 's/.*<meta name="version" content="\([^"]*\)".*/\1/p' | head -n 1; }
local_v=$(v < "$(dirname "$0")/public/index.html")
page=$(curl -fsSL "$1") || { echo "Could not open $1"; exit 2; }
live_v=$(printf '%s\n' "$page" | v)
echo "Local: ${local_v:-none}"
echo "Live:  ${live_v:-none}"
[ -n "$local_v" ] && [ "$local_v" = "$live_v" ]
