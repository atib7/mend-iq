#!/usr/bin/env bash
# Boot the game under a virtual display and exercise the mod. Run after ci/build.py.
set -uo pipefail
cp ci/SmokeTest.java src/main/java/dev/mendinginfo/
python3 - <<'PY'
import json, pathlib
file = pathlib.Path("src/main/resources/fabric.mod.json")
meta = json.loads(file.read_text())
meta["entrypoints"]["client"].append("dev.mendinginfo.SmokeTest")
file.write_text(json.dumps(meta, indent=2))
PY
mkdir -p run
printf 'onboardAccessibility:false\nskipMultiplayerWarning:true\nguiScale:2\n' > run/options.txt
export ALSOFT_DRIVERS=null SHOT="$PWD/out/$MC.png"
timeout 600 xvfb-run -a -s "-screen 0 1280x720x24" bash -c '
  # Take the picture a few seconds after the screen opens.
  ( for i in $(seq 600); do grep -q "SMOKE: settings screen opened" smoke.log 2>/dev/null && break; sleep 1; done
    sleep 8; import -window root "$SHOT" ) &
  ./gradlew runClient --no-daemon --console=plain $(cat gradle-args.txt) > smoke.log 2>&1
  wait'
cp smoke.log "out/$MC.smoke.log"
grep -q "SMOKE: passed" smoke.log
