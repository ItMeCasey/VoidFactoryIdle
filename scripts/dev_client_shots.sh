#!/usr/bin/env bash
# Takes full-size frames of every screen and HUD element with a dev client (1600x900) into neoforge-26.2/run/screenshots (vf_*.png), by
# running scripts/client_scripts/devshots.js. Closes the client, the server and anything still holding port 8850, by pid, when done.
# Usage: bash scripts/dev_client_shots.sh [max seconds, default 600] [world|menu|newgame|probe]
#   probe: joins the dev server and tries to break a machine and play sounds like a survival player would, logging what happens (VF-PROBE lines).
#   newgame: a client with no world opens the New Game screen, creates a world through it and shoots that world (the test world is deleted after).
#   world (default): starts the dev server and a client that joins it, shoots the HUD, inventory, terminal, lab, machines and pause menu.
#   menu: a client with no world, shoots the title screen and the menu screens.
# Goes through the Gradle slot wrapper and the isolated launcher (the client never touches the desktop).
set -u
MAX="${1:-600}"
MODE="${2:-world}"
SIZE="1600x900"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUN="$ROOT/neoforge-26.2/run"
WIN_ROOT="$(cygpath -w "$ROOT")"
close_all() {
  powershell -NoProfile -File $(cygpath -m "$HOME")/.claude/tools/launch-isolated.ps1 -Kill -WorkDir "$WIN_ROOT\neoforge-26.2" >/dev/null 2>&1
  sleep 3
  for pid in $(powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { (\$_.Name -eq 'java.exe' -or \$_.Name -eq 'sh.exe') -and \$_.CommandLine -match 'VoidFactoryIdle' } | ForEach-Object { \$_.ProcessId }" 2>/dev/null); do taskkill //PID "$pid" //F >/dev/null 2>&1 && echo "closed $pid"; done
  for pid in $(netstat -ano | grep ':8850 ' | grep LISTEN | awk '{print $5}' | sort -u); do taskkill //PID "$pid" //F >/dev/null 2>&1 && echo "closed port owner $pid"; done
  rm -f "$RUN/modjs/dev_give.json" "$RUN/modjs/dev_client.json"
}
close_all
mkdir -p "$RUN/modjs"
rm -f "$RUN"/screenshots/vf_*.png
case "$MODE" in guide) echo '{"guide": true}' > "$RUN/modjs/dev_client.json";; smelter) echo '{"probe": true, "smelter": true}' > "$RUN/modjs/dev_client.json";; probe) echo '{"probe": true}' > "$RUN/modjs/dev_client.json";; menu) echo '{"menu": true}' > "$RUN/modjs/dev_client.json";; newgame) echo '{"newgame": true}' > "$RUN/modjs/dev_client.json";; *) echo '{}' > "$RUN/modjs/dev_client.json";; esac
rm -rf "$RUN/saves/Test Factory"*
END=$((SECONDS + MAX))
cd "$ROOT/neoforge-26.2" || exit 1
if [ "$MODE" = "world" ] || [ "$MODE" = "probe" ] || [ "$MODE" = "smelter" ] || [ "$MODE" = "guide" ]; then
  rm -rf "$RUN/world"
  echo '{}' > "$RUN/modjs/dev_give.json"
  bash $HOME/.claude/tools/gradle-slot.sh ./gradlew runServer --no-daemon > "$RUN/dev-server.log" 2>&1 &
  until grep -aq 'Done (' "$RUN/dev-server.log" 2>/dev/null; do [ $SECONDS -ge $END ] && { echo "server did not start"; close_all; exit 1; }; sleep 4; done
  EXTRA="-PvfQuickPlay=127.0.0.1:8850"; DONE="VF-SHOTS world done"; { [ "$MODE" = "probe" ] || [ "$MODE" = "smelter" ]; } && DONE="VF-PROBE done"; [ "$MODE" = "guide" ] && DONE="VF-SHOTS guide done"
elif [ "$MODE" = "newgame" ]; then
  EXTRA=""; DONE="VF-SHOTS newgame done"
else
  EXTRA=""; DONE="VF-SHOTS menu done"
fi
CMD="\"C:\Program Files\Git\bin\bash.exe\" $(cygpath -m "$HOME")/.claude/tools/gradle-slot.sh ./gradlew runClient --no-daemon -PvfSize=$SIZE $EXTRA"
powershell -NoProfile -File $(cygpath -m "$HOME")/.claude/tools/launch-isolated.ps1 -Run -WorkDir "$WIN_ROOT\neoforge-26.2" -Command "$CMD" >/dev/null 2>&1
until sed 's/\x1b\[[0-9;]*m//g' "$RUN/logs/latest.log" 2>/dev/null | grep -aq "$DONE"; do [ $SECONDS -ge $END ] && { echo "client did not finish"; break; }; sleep 4; done
close_all
rm -rf "$RUN/saves/Test Factory"*
# the isolated launcher writes a muted options.txt; give the playable dev client its sound back
sed -i "s/^soundCategory_master:.*/soundCategory_master:0.5/; s/^soundCategory_weather:.*/soundCategory_weather:1.0/" "$RUN/options.txt" 2>/dev/null
ls "$RUN/screenshots" | grep '^vf_'
