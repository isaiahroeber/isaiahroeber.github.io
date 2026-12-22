cd "$(dirname "$0")"
git fetch -q --depth 1 origin states-out && git archive FETCH_HEAD | tar x -C "$OUT"
python3 probe3.py
