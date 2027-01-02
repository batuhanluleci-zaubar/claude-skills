#!/usr/bin/env bash
# Prints what a lead must know before starting a wave: git state, worktrees, branches, disk, cores, memory, API budget.
# --page writes, if there is none, an empty state page, .lead/START-HERE.md, and the workers' preface, .lead/PREFACE.md, with the paths of this machine.
# --hosts h1,h2 (or LEAD_HOSTS) adds load, cores, memory and free disk of each SSH host, read in one call per host.
set -uo pipefail

hosts="${LEAD_HOSTS:-}"; page=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --hosts) [[ -n "${2:-}" ]] || { echo "usage: preflight.sh [--hosts h1,h2]"; exit 2; }; hosts="$2"; shift 2 ;;
    --page) page=1; shift ;;
    *) echo "usage: preflight.sh [--page] [--hosts h1,h2]"; exit 2 ;;
  esac
done

repo="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "not inside a git repository"; exit 2; }
common="$(git rev-parse --git-common-dir)"
main_checkout="$(cd "$common/.." 2>/dev/null && pwd)"
default_branch="$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#^origin/##')"
for b in main master "$(git -C "$main_checkout" branch --show-current)"; do
  [[ -z "$default_branch" ]] && git rev-parse --verify --quiet "refs/heads/$b" >/dev/null && default_branch="$b"; done
default_branch="${default_branch:-main}"

echo "== repo"
echo "here: $repo"
echo "main checkout: $main_checkout"
echo "default branch: $default_branch, current: $(git branch --show-current)"
for f in CLAUDE.md .claude/lead-profile.md; do
  [[ -e "$main_checkout/$f" ]] && echo "found: $f"
done

state="${LEAD_DIR:-$main_checkout/.lead}/START-HERE.md"
if [[ -n "$page" && ! -e "$state" ]] && mkdir -p "$(dirname "$state")"; then
  printf '# State, true now\n'  > "$state"
  for h in "The user's goals, in their order, each: - [ ] their words | what proves it" "First deed of the next lead" "Workers: name, session, model, branch, base, piece, next" "What one piece makes and another uses: maker, user, exact form" \
    "What runs where: log, since when" "Limits" "Standing orders, word for word" "Decided for the user, with its evidence" "Off, and why"; do printf '\n## %s\nnone\n' "$h" >> "$state"; done
  echo "written: $state"
fi
preface="$(dirname "$state")/PREFACE.md"; skill="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tools="$(printf '%q/' "$skill/scripts")"; checkout="$main_checkout"; [[ "$(git -C "$checkout" rev-parse --is-inside-work-tree 2>/dev/null)" == true ]] || checkout="$repo"      # beside a bare repository
if [[ -n "$page" && ! -e "$preface" ]]; then
  lead="$(cd "$(dirname "$state")" && pwd)"; with=; [[ -n "${LEAD_DIR:-}" ]] && with="$(printf 'LEAD_DIR=%q ' "$lead")"
  { [[ -n "$(git remote)" ]] || echo "This repository has no remote: leave out every fetch and push; \"pushed\" means committed."
    TOOLS="$with$tools" REPO="$checkout" LEAD="$lead" awk '/^```text/ { on = 1; next } /^```/ && on { exit } on {
      n = split("box.sh claim.sh order.py", tool, " "); for (i = 1; i <= n; i++) put("<" tool[i] " path>", ENVIRON["TOOLS"] tool[i])
      put("<repo>/.lead", ENVIRON["LEAD"]); put("<path>", ENVIRON["REPO"]); put("<repo>", ENVIRON["REPO"]); print }
      function put(a, b,   at, done) { done = ""; while (at = index($0, a)) { done = done substr($0, 1, at - 1) b; $0 = substr($0, at + length(a)) } $0 = done $0 }' "$skill/references/brief-template.md"
    echo "Tools: $tools"
  } > "$preface"; echo "written: $preface"
elif [[ -n "$page" ]]; then      # the plugin was updated: its folder has another name now; only the path written here is exchanged
  NEW="$tools" python3 -c 'import os, re, sys; p = sys.argv[1]; s = open(p).read(); old = re.findall(r"^Tools: (.+)$", s, re.M)
if old and old[-1] != os.environ["NEW"]: open(p, "w").write(s.replace(old[-1], os.environ["NEW"]))' "$preface"
fi
main_checkout="$checkout"      # the state's place is known; from here on it is asked about its files
# our own folder is no uncommitted change: a merge waits for a clean checkout. In this clone only, never in a commit
if [[ -n "$page" && -z "${LEAD_DIR:-}" ]] && ! git -C "$main_checkout" check-ignore -q .lead/x && [[ -z "$(git -C "$main_checkout" ls-files .lead | head -1)" ]]; then
  mkdir -p "$common/info" && printf '\n/.lead/\n' >> "$common/info/exclude"
fi
if [[ -e "$state" ]]; then
  size="$(wc -c < "$state" | tr -d ' ')"; echo "state page: $state, $size bytes"
  [[ "$size" -gt 8192 ]] && echo "! over 8 KB: a log, not a page. Archive it and write it new, each number once"
fi

echo "== main checkout state"
if [[ -e "$common/MERGE_HEAD" ]]; then echo "MERGE IN PROGRESS in the main checkout: do not touch it"; fi
if [[ -e "$common/rebase-merge" || -e "$common/rebase-apply" ]]; then echo "REBASE IN PROGRESS in the main checkout"; fi
if ! dirty="$(git -C "$main_checkout" status --porcelain 2>&1)"; then
  echo "NOT READABLE: $dirty"
elif [[ -n "$dirty" ]]; then
  echo "uncommitted changes (maybe another lead's; leave them):"
  printf '%s\n' "$dirty" | head -20
else
  echo "clean"
fi

echo "== worktrees"
git worktree list

echo "== branches not merged into $default_branch"
git branch --no-merged "$default_branch" --format='%(refname:short) %(committerdate:short) %(subject)' 2>/dev/null | head -30

echo "== ahead/behind remote"
if git rev-parse --verify --quiet "origin/$default_branch" >/dev/null; then
  git rev-list --left-right --count "$default_branch...origin/$default_branch" | awk '{print "local ahead " $1 ", behind " $2 " (last fetch)"}'
fi

echo "== machine"
if command -v sysctl >/dev/null && sysctl -n hw.ncpu >/dev/null 2>&1; then
  echo "cores: $(sysctl -n hw.ncpu), memory: $(( $(sysctl -n hw.memsize) / 1073741824 )) GB"
elif command -v nproc >/dev/null; then
  echo "cores: $(nproc), memory: $(awk '/MemTotal/ {printf "%d GB", $2/1048576}' /proc/meminfo)"
fi
df -h "$repo" | tail -1 | awk '{print "disk free: " $4 " of " $2 " (" $5 " used)"}'

if [[ -n "$hosts" ]]; then
  echo "== other machines"
  IFS=',' read -r -a host_list <<<"$hosts"
  for h in "${host_list[@]}"; do
    line="$(ssh -o BatchMode=yes -o ConnectTimeout=5 "$h" '
      c=$(sysctl -n hw.ncpu 2>/dev/null || nproc); m=$(( $(sysctl -n hw.memsize 2>/dev/null || awk "/MemTotal/ {print \$2*1024}" /proc/meminfo) / 1073741824 ))
      l=$(uptime | sed "s/.*load averages*: //"); d=$(df -h ~ | tail -1 | awk "{print \$4}")
      echo "cores $c, memory $m GB, load $l, free disk $d"' 2>/dev/null)" || line="unreachable"
    echo "$h: $line"
  done
fi

echo "== GitHub API budget"
if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
  gh api rate_limit --jq '.resources.core | "core: \(.remaining) of \(.limit) left, resets \(.reset | todate)"' 2>/dev/null \
    || echo "rate limit not readable"
else
  echo "gh not installed or not signed in"
fi
