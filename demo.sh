#!/usr/bin/env bash
# The guide's full safety workflow against the simulated TV.
set -euo pipefail
PY=${PYTHON:-python3}; W=$(mktemp -d); S="$W/tv.json"; cd "$(dirname "$0")"
t() { $PY tv.py --fake "$S" "$@"; }
echo "== 1. read-only probe";            t probe
echo "== 2. before screenshot";          t screenshot shots/01-before.png
echo "== 3. dated backup";               REC=$(cd "$W" && $PY "$OLDPWD/tv.py" --fake "$S" backup | sed -n 's/recovery record \([^:]*\):.*/\1/p'); REC="$W/$REC"; echo "record: ${REC#$W/}"
echo "== 4. cleanup candidates";          t candidates | tee "$W/cands.txt"
sed -n 's/candidate (needs your approval): //p' "$W/cands.txt" | grep -v play.games > "$W/approved.txt"; echo "# approved after review (kept play.games):"; cat "$W/approved.txt"
echo "== 5. guard: a list with an essential package is refused"; echo com.android.tv.settings > "$W/bad.txt"; ! t disable "$W/bad.txt"
echo "== 6. disable approved packages in batches"; t disable "$W/approved.txt"
echo "== 7. guarded launcher handover";  t launcher; t probe | grep home_owner
echo "== 8. restore from the recovery record"; t restore "$REC"; t screenshot shots/02-restored.png
echo "== 9. reapply cleanup + launcher";  t disable "$W/approved.txt" >/dev/null; t launcher >/dev/null; t screenshot shots/99-final.png
echo "== 10. lock ADB";                   t lock
! t probe 2>/dev/null && echo "probe after lock: refused (good)"
rm -rf "$W"
