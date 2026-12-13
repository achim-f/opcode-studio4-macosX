#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
# Legt das Startprogramm „OMS Studio 4“ an (Doppelklick startet die App und öffnet den Browser).
#   ./tools/make_app.sh [Zielordner]      Standard: ~/Desktop
set -e
DIR="${0:A:h:h}"
OUT="${1:-$HOME/Desktop}"
APP="$OUT/OMS Studio 4.app"
mkdir -p "$APP/Contents/MacOS"
cat > "$APP/Contents/MacOS/oms-studio4" <<EOS
#!/bin/zsh
DIR="$DIR"
URL="http://127.0.0.1:5129"
if ! curl -s -m 1 "\$URL/api/device" >/dev/null 2>&1; then
  cd "\$DIR" || exit 1
  nohup .venv/bin/python -m studio_patches.app >> "\$DIR/app.log" 2>&1 &
  for i in {1..40}; do curl -s -m 1 "\$URL/api/device" >/dev/null 2>&1 && break; sleep 0.5; done
fi
RES=\$(curl -s -m 3 -X POST "\$URL/api/open" 2>/dev/null)
if [[ "\$RES" == *'"existing":true'* ]]; then
  # Es ist schon ein Fenster offen: es lädt sich selbst neu; hier nur den Standard-Browser nach vorn holen
  BID=\$(/usr/bin/python3 - <<'PY'
import plistlib, pathlib
try:
    data = plistlib.loads((pathlib.Path.home() / "Library/Preferences/com.apple.LaunchServices/com.apple.launchservices.secure.plist").read_bytes())
    bid = "com.apple.Safari"
    for h in data.get("LSHandlers", []):
        if h.get("LSHandlerURLScheme") in ("http", "https") and h.get("LSHandlerRoleAll"):
            bid = h["LSHandlerRoleAll"]; break
    print(bid)
except Exception:
    pass
PY
)
  if [[ -n "\$BID" ]]; then open -b "\$BID"; else open "\$URL"; fi
else
  open "\$URL"
fi
EOS
chmod +x "$APP/Contents/MacOS/oms-studio4"
cat > "$APP/Contents/Info.plist" <<'EOP'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>OMS Studio 4</string>
  <key>CFBundleIdentifier</key><string>local.opcode-studio4.app</string>
  <key>CFBundleExecutable</key><string>oms-studio4</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSUIElement</key><true/>
</dict></plist>
EOP
echo "Startprogramm angelegt: $APP"
