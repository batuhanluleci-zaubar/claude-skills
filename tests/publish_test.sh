#!/usr/bin/env bash
# publish.sh end to end on a scratch repository, with stub gh / claude: (1) from a git WORKTREE on a change branch while
# main is checked out in the main clone (the marketplace layout; rc 128 before 2026-12-07), (2) from the main clone on a
# change branch. Asserts the squash merge landed, the remote and local branch are gone, and the tree holding main is untouched
# in case 1. Usage: tests/publish_test.sh   (exit 0 = pass; nothing outside a mktemp directory is touched)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
fail() { echo "FAIL: $*"; exit 1; }
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t GIT_CONFIG_GLOBAL=/dev/null

git init -q --bare -b main "$T/origin.git"
git clone -q "$T/origin.git" "$T/clone" 2>/dev/null
cd "$T/clone"
mkdir -p src/demo/skill plugins/demo/.claude-plugin
printf -- '---\nname: demo\ndescription: "Demo skill"\n---\nbody\n' > src/demo/skill/SKILL.md
printf '{"name": "demo", "version": "2026.101.1"}\n' > plugins/demo/.claude-plugin/plugin.json
cp "$here/publish.sh" publish.sh
git add -A && git commit -qm seed && git push -q -u origin main

mkdir "$T/bin"
cat > "$T/bin/claude" <<'S'
#!/usr/bin/env bash
exit 0
S
# gh stub: pr view = no PR; pr create = ok; pr merge = a squash merge into origin/main done in a scratch clone. With
# --delete-branch it also does what gh does locally (switch this checkout to main), which fails in a worktree.
cat > "$T/bin/gh" <<S
#!/usr/bin/env bash
set -euo pipefail
case "\$1 \$2" in
  "pr view") exit 1 ;;
  "pr create") exit 0 ;;
  "pr merge")
    br="\$5"
    m="\$(mktemp -d)"; git clone -q "$T/origin.git" "\$m/c" 2>/dev/null
    git -C "\$m/c" fetch -q origin "\$br"
    git -C "\$m/c" merge -q --squash FETCH_HEAD >/dev/null
    git -C "\$m/c" commit -qm "squash \$br"
    git -C "\$m/c" push -q origin main
    rm -rf "\$m"
    for a in "\$@"; do [[ "\$a" == --delete-branch ]] && git checkout -q main; done
    exit 0 ;;
esac
echo "gh stub: unexpected \$*" >&2; exit 3
S
chmod +x "$T/bin/claude" "$T/bin/gh"
export PATH="$T/bin:$PATH" ZS_PLUGINS=demo ZS_REPO=test/test

# case 1: a worktree on a change branch, main checked out in the clone
git -C "$T/clone" worktree add -q -b change1 "$T/wt" main
cd "$T/wt"
sed -i.bak 's/^body$/body one/' src/demo/skill/SKILL.md && rm src/demo/skill/SKILL.md.bak
git commit -qam "change one"
clone_head="$(git -C "$T/clone" rev-parse HEAD)"
./publish.sh > "$T/out1" 2>&1 || { rc=$?; cat "$T/out1"; fail "case 1 exit $rc"; }
git -C "$T/origin.git" show main:plugins/demo/skills/demo/SKILL.md | grep -q "body one" || fail "case 1: published copy not on origin/main"
git -C "$T/origin.git" show main:src/demo/skill/SKILL.md | grep -q "body one" || fail "case 1: source not on origin/main"
[[ "$(git rev-parse HEAD)" == "$(git rev-parse origin/main)" ]] || fail "case 1: worktree not parked on origin/main"
git show-ref -q --verify refs/heads/change1 && fail "case 1: local branch left"
git -C "$T/origin.git" show-ref -q --verify refs/heads/change1 && fail "case 1: remote branch left"
[[ "$(git -C "$T/clone" rev-parse --abbrev-ref HEAD)" == main && "$(git -C "$T/clone" rev-parse HEAD)" == "$clone_head" ]] \
  || fail "case 1: the clone holding main was touched"
grep -q "main is checked out in" "$T/out1" || fail "case 1: no note about the other worktree"

# case 2: the main clone itself on a change branch (no other worktree holds main)
git -C "$T/clone" worktree remove "$T/wt"
cd "$T/clone"
git pull -q --ff-only
git checkout -q -b change2
sed -i.bak 's/^body one$/body two/' src/demo/skill/SKILL.md && rm src/demo/skill/SKILL.md.bak
git commit -qam "change two"
./publish.sh > "$T/out2" 2>&1 || { rc=$?; cat "$T/out2"; fail "case 2 exit $rc"; }
git -C "$T/origin.git" show main:plugins/demo/skills/demo/SKILL.md | grep -q "body two" || fail "case 2: not published"
[[ "$(git rev-parse --abbrev-ref HEAD)" == main && "$(git rev-parse HEAD)" == "$(git rev-parse origin/main)" ]] || fail "case 2: not on main at origin/main"
git show-ref -q --verify refs/heads/change2 && fail "case 2: local branch left"
echo "publish_test: PASS (worktree + main clone)"
