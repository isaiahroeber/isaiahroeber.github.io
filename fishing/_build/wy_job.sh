# Wyoming build. First reuse the source layers saved on wyoming-out, then build data/wy.
cd "$(dirname "$0")"
export RAW="$RUNNER_TEMP/raw"; mkdir -p "$RAW" cache
git fetch -q --depth 1 origin wyoming-out && git archive FETCH_HEAD | tar x -C "$RAW"
if [ ! -f "$RAW/Streams_FishingGuide_PublicView_0.json.gz" ]; then OUT="$RAW" python3 wy_probe.py; fi
rm -f "$RAW/log.txt"; cp "$RAW"/*.gz "$RAW"/*.txt "$RAW"/*.html "$OUT"/
python3 -W ignore wy/build_wy.py
