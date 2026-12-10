#!/usr/bin/env bash
# Starts the dev server (port 8850) and a dev client that joins it, lets scripts/client_scripts/devshots.js take its frames into
# neoforge-26.2/run/screenshots (vf_*.png), then closes the client, the server and anything still holding the port, by pid.
# Usage: bash scripts/dev_client_shots.sh [max seconds, default 420]. Goes through the Gradle slot wrapper and the isolated launcher.
set -u
MAX="${1:-420}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUN="$ROOT/neoforge-26.2/run"
WIN_ROOT="$(cygpath -w "$ROOT")"
close_all() {
  powershell -NoProfile -File C:/Users/casey/.claude/tools/launch-isolated.ps1 -Kill -WorkDir "$WIN_ROOT\neoforge-26.2" >/dev/null 2>&1
  sleep 3
  for pid in $(powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { (\$_.Name -eq 'java.exe' -or \$_.Name -eq 'sh.exe') -and \$_.CommandLine -match 'VoidFactoryIdle' } | ForEach-Object { \$_.ProcessId }" 2>/dev/null); do taskkill //PID "$pid" //F >/dev/null 2>&1 && echo "closed $pid"; done
  for pid in $(netstat -ano | grep ':8850 ' | grep LISTEN | awk '{print $5}' | sort -u); do taskkill //PID "$pid" //F >/dev/null 2>&1 && echo "closed port owner $pid"; done
  rm -f "$RUN/modjs/dev_give.json" "$RUN/modjs/dev_client.json"
}
close_all
rm -rf "$RUN/world" "$RUN"/screenshots/vf_*.png; mkdir -p "$RUN/modjs"
echo '{}' > "$RUN/modjs/dev_give.json"; echo '{}' > "$RUN/modjs/dev_client.json"
cd "$ROOT/neoforge-26.2" || exit 1
bash /c/Users/casey/.claude/tools/gradle-slot.sh ./gradlew runServer --no-daemon > "$RUN/dev-server.log" 2>&1 &
END=$((SECONDS + MAX))
until grep -aq 'Done (' "$RUN/dev-server.log" 2>/dev/null; do [ $SECONDS -ge $END ] && { echo "server did not start"; close_all; exit 1; }; sleep 4; done
powershell -NoProfile -File C:/Users/casey/.claude/tools/launch-isolated.ps1 -Run -WorkDir "$WIN_ROOT\neoforge-26.2" -Command '"C:\Program Files\Git\bin\bash.exe" C:/Users/casey/.claude/tools/gradle-slot.sh ./gradlew runClient --no-daemon -PvfQuickPlay=127.0.0.1:8850' >/dev/null 2>&1
until sed 's/\x1b\[[0-9;]*m//g' "$RUN/logs/latest.log" 2>/dev/null | grep -aq "VF-SHOTS world done"; do [ $SECONDS -ge $END ] && { echo "client did not finish"; break; }; sleep 4; done
close_all
ls "$RUN/screenshots" | grep '^vf_'
