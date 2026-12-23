cd "$(dirname "$0")"
R=$(git rev-parse --show-toplevel)
git fetch -q --depth 1 origin states-out && git -C "$R" archive FETCH_HEAD | tar x -C "$OUT"
export RAW="$RUNNER_TEMP/raw"; mkdir -p "$RAW" ../cache
sed -n "s/^py //p" REQUEST | while read -r s; do python3 -W ignore $s; done
cp -r "$OUT"/. "$RAW"/
for s in $(cat REQUEST | sed -n "s/^live //p"); do
  mkdir -p "$RUNNER_TEMP/pw" && (cd "$RUNNER_TEMP/pw" && npm i --silent playwright-core@1.48.0 >/dev/null 2>&1); NODE_PATH="$RUNNER_TEMP/pw/node_modules" node live_test.js $s
done
grep -q ^steps REQUEST && { mkdir -p "$RUNNER_TEMP/pw"; (cd "$RUNNER_TEMP/pw" && npm i --silent playwright-core@1.48.0 >/dev/null 2>&1); NODE_PATH="$RUNNER_TEMP/pw/node_modules" node live2.js; }
for s in $(cat REQUEST | sed -n "s/^build //p"); do ST=$s python3 -W ignore build_st.py; done
