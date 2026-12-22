# Live test of the branch's app (the data build is in wy/build_job.sh.txt).
cd "$(dirname "$0")"
git fetch -q --depth 1 origin wyoming-out && git archive FETCH_HEAD | tar x -C "$OUT"; rm -rf "$OUT/shots" "$OUT/log.txt"
cp "$PWD/wy/live_test.js" "$RUNNER_TEMP/"; (cd wy && npm i --no-save --no-package-lock playwright-core >/dev/null 2>&1)
node wy/live_test.js
