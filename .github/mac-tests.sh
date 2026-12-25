#!/bin/bash
# Runs on the owner's Mac mini when a commit is pushed to refs/heads/mac-test/<name>.
# A plus joins parts that share a machine. On GitHub .github/workflows/checks.yml runs every part on its own machine (PART).
# Line 1 of .github/mac-part.txt: which parts run: core unit flow shots-pro shots-se shots-max xxl languages films. Line 2 (optional): only these unit tests or films.
# Uses only simulators made here (by ID) and deletes them at the end. The results are public.
set -uo pipefail
cd "$(dirname "$0")/../ios" || exit 1
PARTS=" ${PART:-$(head -1 ../.github/mac-part.txt)} "; PARTS="${PARTS//+/ }"
ONLY=$(sed -n 2p ../.github/mac-part.txt)
OUT="${RESULTS_DIR:?}"; BUNDLE=com.beetbox.app; FAILED=""; CREATED=()
mkdir -p "$OUT/logs"
W=$(mktemp -d) || exit 1
cleanup() {
  for id in "${CREATED[@]:-}"; do [ -n "$id" ] && { xcrun simctl shutdown "$id"; xcrun simctl delete "$id"; } >/dev/null 2>&1; done
}
trap cleanup EXIT
stamp() { echo "===== $(date -u '+%H:%M:%S') $*" | tee -a "$OUT/logs/timeline.txt"; }
has() { [[ "$PARTS" == *" $1 "* ]]; }
RT=$(xcrun simctl list runtimes -j | python3 -c "import json,sys; r=[x for x in json.load(sys.stdin)['runtimes'] if x.get('isAvailable') and x.get('platform')=='iOS']; r.sort(key=lambda x:[int(p) for p in x['version'].split('.')]); print(r[-1]['identifier'])")
{ echo "parts:$PARTS"; git rev-parse HEAD; xcodebuild -version; echo "$RT"; sw_vers; } > "$OUT/BUILD-INFO.txt"

if has core; then
  stamp core; (cd Core && swift test --scratch-path "$W/core") > "$OUT/logs/core.txt" 2>&1 || FAILED="$FAILED core"
fi
[ "$PARTS" = " core " ] && { mkdir -p "$OUT/crashes"; cp ~/Library/Logs/DiagnosticReports/Beetbox-* "$OUT/crashes/" 2>/dev/null
stamp "end, failed:${FAILED:- none}"; [ -z "$FAILED" ]; exit; }
xcodegen generate || exit 1
BUILDFOR="generic/platform=iOS Simulator"; [ -n "${SIMULATOR_ID:-}" ] && BUILDFOR="id=$SIMULATOR_ID"
stamp build
xcodebuild build-for-testing -project Beetbox.xcodeproj -scheme Beetbox -configuration Debug -destination "$BUILDFOR" \
  -derivedDataPath "$DERIVED_DATA" -clonedSourcePackagesDirPath "$PACKAGES_DIR" CODE_SIGNING_ALLOWED=NO > "$OUT/logs/build.txt" 2>&1
grep -E "(error|warning):" "$OUT/logs/build.txt" | sort -u > "$OUT/logs/build-problems.txt"
grep -qF "** TEST BUILD SUCCEEDED **" "$OUT/logs/build.txt" || { grep "error:" "$OUT/logs/build-problems.txt"; exit 1; }
APP="$DERIVED_DATA/Build/Products/Debug-iphonesimulator/Beetbox.app"

newsim() { # label, device types...; sets UDID
  local label=$1; shift; UDID=""
  for t in "$@"; do UDID=$(xcrun simctl create "Beetbox-$label-$$" "com.apple.CoreSimulator.SimDeviceType.$t" "$RT" 2>/dev/null) && { echo "$label: $t" >> "$OUT/BUILD-INFO.txt"; break; }; done
  [ -n "$UDID" ] || { echo "no simulator for $label"; exit 1; }
  CREATED+=("$UDID"); xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b >/dev/null
  xcrun simctl status_bar "$UDID" override --time 9:41 --batteryState charged --batteryLevel 100 >/dev/null 2>&1
  xcrun simctl install "$UDID" "$APP"
  # A new simulator is busy with itself for a while, and the first start of an app is the slowest.
  xcrun simctl launch "$UDID" $BUNDLE -demoData -noAds -skipOnboarding -screen morning >/dev/null 2>&1; sleep 90
  xcrun simctl terminate "$UDID" $BUNDLE >/dev/null 2>&1
}
ready() { # xcodebuild shuts the simulator down after some runs
  xcrun simctl boot "$UDID" 2>/dev/null; xcrun simctl bootstatus "$UDID" -b >/dev/null
  xcrun simctl status_bar "$UDID" override --time 9:41 --batteryState charged --batteryLevel 100 >/dev/null 2>&1
}
runtests() { # log name (used once per run), test identifiers...
  local log=$1 t; shift; local only=(); for t in "$@"; do only+=("-only-testing:$t"); done
  stamp "$log $*"
  xcodebuild test-without-building -project Beetbox.xcodeproj -scheme Beetbox -configuration Debug -destination "id=$UDID" \
    -derivedDataPath "$DERIVED_DATA" -clonedSourcePackagesDirPath "$PACKAGES_DIR" -parallel-testing-enabled NO CODE_SIGNING_ALLOWED=NO \
    -resultBundlePath "$W/$log.xcresult" "${only[@]}" > "$W/$log.txt" 2>&1
  local rc=$?
  grep -E "DIAG|error:|Test Case .*(passed|failed|skipped)|Executed [0-9]+ test|[*][*] TEST" "$W/$log.txt" > "$OUT/logs/$log.txt"
  xcrun xcresulttool get test-results summary --path "$W/$log.xcresult" > "$OUT/logs/$log-summary.json" 2>/dev/null
  [ $rc = 0 ] || { FAILED="$FAILED $log"; xcrun xcresulttool export attachments --only-failures --path "$W/$log.xcresult" --output-path "$OUT/failures-$log" >/dev/null 2>&1; tail -c 200000 "$W/$log.txt" > "$OUT/logs/$log-full.txt"; }
}
pictures() { # log name, folder
  mkdir -p "$W/att-$1" "$2"
  xcrun xcresulttool export attachments --path "$W/$1.xcresult" --output-path "$W/att-$1" >/dev/null 2>&1
  python3 tools/name_screenshots.py "$W/att-$1"
  find "$W/att-$1" -name '*.png' ! -name '*-*-*-*-*' -exec mv {} "$2/" \;
}

if has unit; then newsim unit iPhone-17-Pro iPhone-16-Pro; runtests unit ${ONLY:-BeetboxTests}; fi
if has flow; then newsim flow iPhone-17-Pro iPhone-16-Pro; runtests flow BeetboxUITests/FlowTests; fi
PRO="iPhone-17-Pro iPhone-16-Pro"; SE="iPhone-SE-3rd-generation"; MAX="iPhone-17-Pro-Max iPhone-16-Pro-Max"; T=BeetboxUITests/ScreenshotTests
shots() { # label, device types
  newsim "$@"
  runtests "shots-$1" $T/testStages $T/testMoments $T/testHome; pictures "shots-$1" "$W/screens/$1"
  ready; xcrun simctl ui "$UDID" appearance dark
  TEST_RUNNER_SHOT_DARK=1 runtests "dark-$1" $T/testHome; pictures "dark-$1" "$W/screens/$1-dark"
}
has shots-pro && shots pro $PRO
has shots-se && shots se $SE
has shots-max && shots max $MAX
if has xxl; then newsim xxl $SE; runtests xxl $T/testLargeText; pictures xxl "$W/screens/xxl"; fi
if has languages; then newsim languages $PRO; runtests languages $T/testLanguages; pictures languages "$W/screens/languages"; fi
if [ -d "$W/screens" ]; then
  # Smaller files of the same width, the upload is shared.
  mkdir -p "$OUT/pictures"
  for p in "$W"/screens/*/*.png; do
    d="$OUT/pictures/$(basename "$(dirname "$p")")"; mkdir -p "$d"
    sips -s format jpeg -s formatOptions 82 "$p" --out "$d/$(basename "$p" .png).jpg" >/dev/null 2>&1
  done
fi
if has films; then
  mkdir -p "$OUT/recordings"; newsim film iPhone-17-Pro iPhone-16-Pro
  for t in ${ONLY:-$(grep -oE "func test[0-9][A-Za-z]+" Tests/BeetboxUITests/FilmTests.swift | awk '{print $2}')}; do
    ready; xcrun simctl terminate "$UDID" $BUNDLE >/dev/null 2>&1; xcrun simctl uninstall "$UDID" $BUNDLE; xcrun simctl install "$UDID" "$APP"; sleep 20
    xcrun simctl io "$UDID" recordVideo --codec h264 --force "$W/$t.mov" >/dev/null 2>&1 & R=$!
    runtests "film-$t" "BeetboxUITests/FilmTests/$t"
    kill -INT $R; wait $R
    pictures "film-$t" "$OUT/film-pictures"
    if command -v ffmpeg >/dev/null; then
      ffmpeg -nostdin -loglevel error -y -i "$W/$t.mov" -vf "fps=30,scale=590:-2" -c:v libx264 -preset fast -crf 27 -pix_fmt yuv420p -movflags +faststart -an "$OUT/recordings/$t.mp4"
    else mv "$W/$t.mov" "$OUT/recordings/"; fi
  done
fi
[ -n "${GITHUB_ACTIONS:-}" ] && mkdir -p "$OUT/crashes" && cp ~/Library/Logs/DiagnosticReports/Beetbox-* "$OUT/crashes/" 2>/dev/null
stamp "end, failed:${FAILED:- none}"
[ -z "$FAILED" ]
