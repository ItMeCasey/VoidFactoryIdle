#!/usr/bin/env bash
# Runs the headless dev server (NeoForge 26.2, port 8850) with the self test on, waits for it to finish, closes everything it started and
# prints the lines that matter.   Usage: bash scripts/dev_server_check.sh [max seconds, default 300] [log path]
# Needs neoforge-26.2/run/eula.txt (git-ignored). Goes through the Gradle slot wrapper. Exit code 0 only when the self test ended with failures=0.
set -u
MAX="${1:-300}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG="${2:-$ROOT/neoforge-26.2/run/dev-server.log}"
rm -rf "$ROOT/neoforge-26.2/run/world"   # every run starts from a fresh void world
mkdir -p "$ROOT/neoforge-26.2/run/modjs"
echo '{"selftest": true}' > "$ROOT/neoforge-26.2/run/modjs/dev.json"
cd "$ROOT/neoforge-26.2" || exit 1
bash /c/Users/casey/.claude/tools/gradle-slot.sh ./gradlew runServer --no-daemon > "$LOG" 2>&1 &
RUN_PID=$!
END=$((SECONDS + MAX))
while [ $SECONDS -lt $END ]; do
  if grep -aqE "SELFTEST DONE|Failed to start the minecraft server|Could not resolve|FAILURE: Build failed|error: " "$LOG" 2>/dev/null; then sleep 8; break; fi
  kill -0 "$RUN_PID" 2>/dev/null || break
  sleep 3
done
# nothing of ours may stay running: close this project's server and the run, by pid
for pid in $(powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | Where-Object { \$_.CommandLine -match 'VoidFactoryIdle' } | ForEach-Object { \$_.ProcessId }" 2>/dev/null); do
  taskkill //PID "$pid" //F >/dev/null 2>&1 && echo "closed leftover java process $pid"
done
kill "$RUN_PID" 2>/dev/null
rm -f "$ROOT/neoforge-26.2/run/modjs/dev.json"
sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -aE "SELFTEST|Void Factory:|\[STARTUP\]|\[SERVER\]|\[CLIENT\]|script pack|ERROR|Exception|Done \(|error:" | grep -avE "oshi|HkeyPerformance|Win32Exception|jna|game rules:" | cut -c1-300
sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -aq "SELFTEST DONE failures=0" && ! sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -aq "SELFTEST FAIL"
