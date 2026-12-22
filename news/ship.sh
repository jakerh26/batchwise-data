#!/bin/bash
# Publishes drafts/*.json and pushes. If another run pushed first, it starts from their version, re-checks ours on top, and retries.
# usage: bash ship.sh "message"       (with no drafts it only saves seen.json)
cd "$(dirname "$0")" || exit 1
MINE=$(mktemp); cp seen.json "$MINE" 2>/dev/null
export GIT_AUTHOR_NAME="TrueBud News" GIT_AUTHOR_EMAIL="news@truebud.invalid" GIT_COMMITTER_NAME="TrueBud News" GIT_COMMITTER_EMAIL="news@truebud.invalid"
git add covers art && { git diff --cached --quiet || git commit -q -m "News: picture code"; }
CODE=$(git rev-list --reverse "$(git merge-base origin/main HEAD)..HEAD" -- covers art)
for try in 1 2 3 4; do
  git fetch -q --depth=50 origin main || { sleep 10; continue; }
  git checkout -q -f -B main origin/main || exit 1
  for c in $CODE; do git cherry-pick --allow-empty "$c" >/dev/null 2>&1 || { git cherry-pick --abort; echo "STOPPED: our picture code clashes with another run's"; exit 1; }; done
  python3 - "$MINE" <<'P'
import json, os, sys
def read(p):
    try: return json.load(open(p))
    except Exception: return []
u = {x["url"]: x for x in read("seen.json") + read(sys.argv[1])}; json.dump(list(u.values()), open("seen.json", "w"), ensure_ascii=False, indent=1)
P
  if ls drafts/*.json >/dev/null 2>&1; then python3 publish.py add drafts/*.json || { echo "STOPPED: fix or remove the failing draft, then run this again"; exit 1; }; fi
  git add feed.json stories img seen.json; git diff --cached --quiet || git commit -q -m "${1:-News update}"
  [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] && { echo "nothing to push"; exit 0; }
  git diff --name-only origin/main HEAD | grep -qv '^news/' && { echo "STOPPED: this would change something outside news/"; exit 1; }
  git push -q origin main && { echo "pushed $(git rev-parse --short HEAD)"; mkdir -p shipped; mv drafts/*.json shipped/ 2>/dev/null; exit 0; }
  sleep $((try * 7))
done
echo "FAILED to push after 4 tries"; exit 1
