# Sourced by the tests: parts that share nothing run at the same time, each with its own folder $T; their output comes in the order they were started.
here="$(cd "$(dirname "$0")/.." && pwd)"; S="$here/scripts"; ALL="$(mktemp -d)"; started=; trap 'wait 2>/dev/null; rm -rf "$ALL"' EXIT
fail=0; n=0; ok() { n=$((n+1)); echo "ok   $1"; }; bad() { n=$((n+1)); echo "FAIL $1"; fail=1; }
check() { if grep -qE -- "$2" <<<"$3"; then ok "$1"; else bad "$1"; echo "$3" | sed 's/^/     /'; fi; }
nocheck() { if grep -qE -- "$2" <<<"$3"; then bad "$1"; echo "$3" | sed 's/^/     /'; else ok "$1"; fi; }
code() { if [[ "$2" == "$3" ]]; then ok "$1"; else bad "$1: exit $3, expected $2"; fi; }
unset CLAUDE_CODE_SESSION_ID LEAD_DIR LEAD_BOX; export PYTHONDONTWRITEBYTECODE=1
part() {   # part NAME: runs the function NAME
  started+=" $1"; mkdir "$ALL/$1"
  ( trap - EXIT; T="$ALL/$1"; "$1"; echo "$n $fail" > "$ALL/$1.end" ) > "$ALL/$1.out" 2>&1 &
}
finish() {   # finish "all ... passed": a part that stopped before its end is a failure too
  local p c f; wait
  for p in $started; do
    echo "== $p"; cat "$ALL/$p.out"; c=0; f=1; read -r c f 2>/dev/null < "$ALL/$p.end" || echo "FAIL $p stopped before its end"
    n=$((n + c)); [[ "$f" == 0 ]] || { fail=1; broken+=" $p"; }
  done
  echo "$n checks"; if [[ $fail == 0 ]]; then echo "$1"; else echo "FAILED in:${broken:- the start}"; fi; exit $fail
}
