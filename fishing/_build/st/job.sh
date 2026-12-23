cd "$(dirname "$0")"
R=$(git rev-parse --show-toplevel)
git fetch -q --depth 1 origin states-out && git -C "$R" archive FETCH_HEAD | tar x -C "$OUT"
export RAW="$RUNNER_TEMP/raw"; mkdir -p "$RAW" ../cache; cp -r "$OUT"/. "$RAW"/
for s in $(cat REQUEST | sed -n 's/^build //p'); do ST=$s python3 -W ignore build_st.py; done
for s in $(cat REQUEST | sed -n 's/^py //p'); do python3 -W ignore $s; done
