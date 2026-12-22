cd "$(dirname "$0")"
R=$(git rev-parse --show-toplevel)
git fetch -q --depth 1 origin states-out && git -C "$R" archive FETCH_HEAD | tar x -C "$OUT"
ls "$OUT"
python3 probe1.py > "$OUT/probe1.txt" 2>&1
python3 probe2.py 2>/dev/null | cut -c1-200
python3 probe3.py | cut -c1-200
