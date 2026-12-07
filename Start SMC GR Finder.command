#!/bin/bash
# Starts the SMC School GR-Number Finder. Keep this window open (you can minimise it).
# If the app ever stops unexpectedly, it is restarted automatically. Output goes to logs/app.log.
cd "$(dirname "$0")"
mkdir -p logs
PORT=$(sqlite3 smc_gr_data.db "select value from settings where key='port'" 2>/dev/null)
PORT=${PORT:-5050}
if curl -s -o /dev/null "http://127.0.0.1:$PORT/login"; then
  echo "SMC GR Finder is already running: http://127.0.0.1:$PORT"
  open "http://127.0.0.1:$PORT"
  exit 0
fi
python3 -c "import flask, xlrd, openpyxl" 2>/dev/null || python3 -m pip install --user -q -r requirements.txt
while true; do
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') starting GR Finder ===" >> logs/app.log
  python3 -u smc_gr_finder.py --no-browser 2>&1 | tee -a logs/app.log
  code=${PIPESTATUS[0]}
  if [ "$code" -eq 0 ] || [ "$code" -eq 130 ] || [ "$code" -eq 143 ]; then   # normal stop, Ctrl+C, or Stop button
    echo "=== $(date '+%Y-%m-%d %H:%M:%S') GR Finder stopped (code $code) ===" | tee -a logs/app.log
    echo "Stopped. Double-click 'SMC GR Finder' on the Desktop to start it again. You can close this window."
    break
  fi                                                                       # anything else (crash, Restart) → restart
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') app stopped unexpectedly (code $code) — restarting in 3 seconds ===" | tee -a logs/app.log
  sleep 3
done
