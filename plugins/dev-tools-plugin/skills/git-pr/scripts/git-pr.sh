#!/bin/bash
# git-pr.sh -- the only command the git-pr skill runs.
#
# WHY ONE SCRIPT
#
# SKILL.md pre-approves this file, and nothing else, in `allowed-tools`. A
# pre-approved command runs with no permission prompt in every mode: it passes
# the "Run outside of the sandbox" check, and auto mode resolves it before the
# classifier. So this file is the safety boundary. Whatever it can do, a
# no-prompt /git-pr run can do -- and nothing more, because any other command
# Claude tries still goes through the normal prompts.
#
# WHAT IT WILL NEVER DO
#
#   push --force, reset, clean, rebase, stash, cherry-pick, amend,
#   merge --admin (on Forgejo: force_merge), or delete a branch whose commits
#   are not safely merged.
#   (The one stash is git's own --autostash around the base fast-forward in
#   the main checkout, and only after a dry merge proved that the edits there
#   re-apply cleanly -- see update_base_holder.)
#
# Fast-forwards aside, the one merge it starts locally is origin/<base> into
# the feature branch, and only when the PR would conflict -- after everything
# is committed and pushed, so the tree is clean. That leaves the history linear enough for a
# plain push; a rebase would need a force push. `abort` is the only way back
# out of it (git merge --abort), and since the merge began from a clean tree,
# all it can discard is edits made to resolve that merge.
#
# Every step that could change something checks first. When a check fails the
# script prints "STOP: <reason>", exits 3, and changes nothing after that point.
# A STOP is for the human; the skill reports it and moves on. "RESOLVE:" (exit
# 4) is not a failure: the base merge is waiting for its conflicts to be
# edited, then `continue`.
#
# LINKED WORKTREES (claude -w)
#
# git lets only one checkout hold a branch, and the main checkout holds the
# base branch. So in a linked worktree "back on base and pulled" means: fast-
# forward the base branch where it is checked out (--ff-only; uncommitted
# edits there are carried over when they provably re-apply cleanly, otherwise
# it is a note, never a STOP -- the PR is merged by then), and park this
# worktree on origin/<base> as a detached HEAD. A parked worktree with nothing
# left in it prints EXIT_WORKTREE=remove: the skill then leaves it
# (ExitWorktree), which removes it and puts the session back in the main
# checkout.
#
# FORGES
#
# Git does the commit, push and merges; the forge holds the PR. Two are known:
# GitHub, through gh, and Forgejo -- Gitea and Codeberg speak the same API --
# through its REST API, with curl and jq. The pr_* functions are the whole
# adapter: another forge is one more branch in each of them.
#
# Which forge serves origin is read from git config, never probed: a probe
# would send a token to a host nobody named. Unset means GitHub (gh also knows
# GitHub Enterprise hosts). The keys are matched against
# https://<host>/<owner>/<repo> of origin, so one global entry covers every
# repo on a host, whatever the protocol and port of the remote:
#
#   git config --global git-pr.https://git.example.org.forge forgejo
#   git config --global git-pr.https://git.example.org.url https://git.example.org
#
#   forge         github | forgejo | gitea
#   url           Forgejo only: where its API answers, a space-separated list
#                 tried in order; the first that answers is used. Default
#                 https://<host>. Plain http is refused, because it sends the
#                 token as clear text -- except to this machine (127.0.0.1),
#                 or with allowHttp.
#   allowHttp     true: accept a plain-http url anyway.
#   gitOverHttps  Forgejo only. true: fetch and push go to the url that
#                 answered, with the token, instead of to origin as it is
#                 configured. For an ssh origin whose key asks for a touch on
#                 every connection.
#   controlRun    the token is not in the environment; it opens through
#                 `control-run <this name>` (see THE TOKEN). For GitHub it means
#                 that the everyday login of git and gh can only read.
#   cloudflareAccess  Forgejo only. true: the https url is behind a Cloudflare
#                 Access login. The script passes it with the user's own
#                 login, through `cloudflared` (see CLOUDFLARE ACCESS).
#
# THE TOKEN
#
# The Forgejo token comes from FORGEJO_TOKEN (or GITEA_TOKEN), scopes
# write:repository and read:user. No redirect is ever followed.
#
# It is read once and removed from the environment before anything else runs:
# git, its hooks and every other child would inherit it, and on macOS other
# programs can read the environment of most programs. curl gets the token on
# stdin and git through a pipe (a credential helper), never as an argument.
#
# CLOUDFLARE ACCESS
#
# With cloudflareAccess the script asks `cloudflared access token` for the
# login of the person at this machine and sends it as the header
# cf-access-token, to that https url only. No service token: the lock in front
# of the forge stays "a person signed in", with no second door for a machine.
# cloudflared keeps the login in ~/.cloudflared for as long as the Access
# application allows (often 24 hours). When it is missing or too old, the
# script runs `cloudflared access login`, which opens the browser, and waits
# for the sign-in (GIT_PR_CF_LOGIN_WAIT seconds, default 180).
#
# That login is a plain file already, and alone it opens only the outer lock:
# the forge still asks for its own token. So it reaches git as environment
# (GIT_CONFIG_*), the one door git has for a header.
#
# With controlRun set, a token in the environment means this process was
# started through control-run: the user saw a card and touched a key for this
# one command. Without the token, `status`, `commit` and `abort` work offline
# and every other command STOPs with the control-run line to use -- so one
# /git-pr run costs one card, and nothing asks for a touch on the side.
#
# GitHub needs no token here: gh and git have their own login. With controlRun
# set that login can only read, and the one that writes comes as GH_TOKEN from
# control-run. It is taken out of the environment in the same way, and only gh
# and the git commands that talk to origin get it. Because reading is free,
# `status` still fetches and `sync` needs no card, for every repo that the
# read-only login can see. For the others both behave as on Forgejo.
#
# USAGE
#
#   git-pr.sh discover [dir]
#   git-pr.sh status   <repo> [--base <branch>]
#   git-pr.sh sync     <repo> [--base <branch>]
#   git-pr.sh commit   <repo> --message-file - [--new-branch <name>] [--base <branch>] <<'MSG'
#   <title>
#
#   <PR body>
#   MSG
#   git-pr.sh ship     <repo> [--base <branch>] [--no-merge]
#   git-pr.sh continue <repo> [--base <branch>] [--no-merge]
#   git-pr.sh abort    <repo> [--base <branch>]
#
# `commit` is local: it commits the work and keeps the message in the git dir
# for `ship`, which pushes, opens the PR and merges. (`ship --message-file -`
# still does both in one step.) `--message-file -` reads the message from
# stdin, so no message file is ever written into a working tree, where
# `git add -A` would commit it. A real file path works too, but not one inside
# the repo.
#
# bash 3.2: /bin/bash on a fresh Mac. No mapfile, no ${var,,}.

set -uo pipefail

# Out of the environment at once -- see THE TOKEN.
FJ_TOKEN="${FORGEJO_TOKEN:-${GITEA_TOKEN:-}}"
unset FORGEJO_TOKEN GITEA_TOKEN
# The GitHub token of a control-run job. Filled by forge_config, and only when
# git-pr.controlRun is set: otherwise GH_TOKEN is gh's own business.
GH_CARD_TOKEN=""

gh() {
  if [ -n "$GH_CARD_TOKEN" ]; then GH_TOKEN="$GH_CARD_TOKEN" command gh "$@"; else command gh "$@"; fi
}

# How long to wait for a Cloudflare Access sign-in in the browser, in seconds.
CF_LOGIN_WAIT="${GIT_PR_CF_LOGIN_WAIT:-180}"
case "$CF_LOGIN_WAIT" in '' | *[!0-9]*) CF_LOGIN_WAIT=180 ;; esac

SELF="$0"
MAX_NEW_FILES=300
MAX_NEW_FILE_BYTES=5000000
DIFF_LINES=400
CONFLICT_DIFF_LINES=300

TMP_FILES=""
cleanup() { [ -z "$TMP_FILES" ] || rm -f $TMP_FILES; }
trap cleanup EXIT

stop() {
  echo "STOP: $*"
  exit 3
}

usage() {
  sed -n '/^# USAGE/,/^# bash/p' "$0" | sed '1d;$d;s/^# \{0,1\}//'
  exit 2
}

g() { git -C "$REPO" "$@"; }

# Last lines of a failed command, indented, so a STOP explains itself.
tail_of() { printf '%s\n' "$1" | tail -n 8 | sed 's/^/    /'; }

# A failed command's first lines on one line, for a RESULT note.
one_line() { printf '%s\n' "$1" | sed -n '1,3p' | tr '\t\n' '  ' | sed 's/  */ /g;s/ $//' | cut -c1-200; }

# ---------------------------------------------------------------------------
# arguments

CMD="${1:-}"
[ -n "$CMD" ] || usage
shift

REPO=""
BASE_OPT=""
MSG_FILE=""
NEW_BRANCH=""
NO_MERGE=0

if [ "$CMD" != "discover" ]; then
  [ $# -ge 1 ] || usage
  REPO="$1"
  shift
fi

while [ $# -gt 0 ]; do
  case "$1" in
    --base) BASE_OPT="${2:-}"; shift 2 ;;
    --message-file) MSG_FILE="${2:-}"; shift 2 ;;
    --new-branch) NEW_BRANCH="${2:-}"; shift 2 ;;
    --no-merge) NO_MERGE=1; shift ;;
    *) if [ "$CMD" = "discover" ] && [ -z "$REPO" ]; then REPO="$1"; shift; else usage; fi ;;
  esac
done

# ---------------------------------------------------------------------------
# discover: repos directly under the folder, or the folder itself

if [ "$CMD" = "discover" ]; then
  dir="${REPO:-.}"
  [ -d "$dir" ] || stop "$dir is not a folder"
  found=0
  for d in "$dir"/*/; do
    if [ -e "${d}.git" ]; then
      echo "REPO $(cd "$d" && pwd)"
      found=1
    fi
  done
  if [ $found -eq 0 ] && [ -e "$dir/.git" ]; then
    echo "REPO $(cd "$dir" && pwd)"
    found=1
  fi
  [ $found -eq 1 ] || echo "NO_REPOS"
  exit 0
fi

# ---------------------------------------------------------------------------
# shared state

[ -d "$REPO" ] || stop "$REPO is not a folder"
# Physical path: `git worktree list` prints physical paths, and base_holder
# compares against them.
REPO="$(cd "$REPO" && pwd -P)"
[ -e "$REPO/.git" ] || stop "$REPO is not a git repo"
g remote get-url origin >/dev/null 2>&1 || stop "$REPO has no remote named origin"

# `read_state nofetch` asks nobody: not origin, not the forge. What it knows of
# origin is then as old as the last fetch.
read_state() {
  local out f offline=0
  [ "${1:-}" != "nofetch" ] || offline=1
  FETCHED=no
  if [ $offline -eq 0 ]; then
    # Over https, and with the token of a card, the address and the token come
    # from the forge setup.
    if [ $GIT_OVER_HTTPS -eq 1 ] || [ -n "$GH_CARD_TOKEN" ]; then forge_init || stop "$FORGE_PROBLEM"; fi
    if out="$(gn fetch --prune origin 2>&1)"; then
      FETCHED=yes
    elif [ $NEEDS_CARD -eq 0 ]; then
      tail_of "$out"
      stop "git fetch failed"
    elif [ "$CMD" = "sync" ]; then
      stop "$(card_hint)"
    else
      # GitHub, and the read-only login does not see this repo. The card does.
      offline=1
    fi
  fi

  if [ -n "$BASE_OPT" ]; then
    git check-ref-format --branch "$BASE_OPT" >/dev/null 2>&1 || stop "--base '$BASE_OPT' is not a branch name"
    BASE="$BASE_OPT"
  else
    BASE="$(g symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null | sed 's@^origin/@@')"
    if [ -z "$BASE" ]; then
      for f in main master; do
        if g show-ref --verify --quiet "refs/remotes/origin/$f"; then BASE="$f"; break; fi
      done
    fi
  fi
  [ -n "$BASE" ] || stop "cannot find the default branch (no origin/HEAD, origin/main or origin/master)"
  g show-ref --verify --quiet "refs/remotes/origin/$BASE" || stop "origin/$BASE does not exist"

  GITDIR="$(g rev-parse --absolute-git-dir)"
  IS_WORKTREE=0
  [ "$GITDIR" = "$(g rev-parse --path-format=absolute --git-common-dir)" ] || IS_WORKTREE=1

  # A detached HEAD on origin/BASE is where a finished worktree is parked (see
  # LINKED WORKTREES); work started there ships on a new branch, like work on
  # BASE itself. Any other detached HEAD needs a human.
  DETACHED=0
  if ! CUR="$(g symbolic-ref --quiet --short HEAD)"; then
    g merge-base --is-ancestor HEAD "origin/$BASE" 2>/dev/null \
      || stop "detached HEAD that is not on origin/$BASE -- check out a branch first"
    DETACHED=1
    CUR="(detached HEAD on origin/$BASE)"
  fi

  for f in REBASE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do
    [ -e "$GITDIR/$f" ] && stop "a rebase, cherry-pick or revert is in progress"
  done
  # The one merge this script starts: origin/BASE into a feature branch (see
  # ship). It is resumed with `continue`. Any other merge needs a human.
  RESOLVING=0
  if [ -e "$GITDIR/MERGE_HEAD" ]; then
    if [ $DETACHED -eq 0 ] && [ "$CUR" != "$BASE" ] \
      && g merge-base --is-ancestor MERGE_HEAD "origin/$BASE" 2>/dev/null; then
      RESOLVING=1
    else
      stop "a merge is in progress that is not $BASE into a feature branch"
    fi
  elif [ -n "$(g diff --name-only --diff-filter=U)" ]; then
    stop "the working tree has unresolved conflicts"
  fi

  DIRTY="$(g status --porcelain --untracked-files=all | wc -l | tr -d ' ')"
  AHEAD="$(g rev-list --count "origin/$BASE..HEAD")"
  BEHIND="$(g rev-list --count "HEAD..origin/$BASE")"
  HEAD_SHA="$(g rev-parse HEAD)"
  MERGED_PR=""

  if [ $RESOLVING -eq 1 ]; then
    CASE="RESOLVING"
  elif [ $DETACHED -eq 1 ] || [ "$CUR" = "$BASE" ]; then
    if [ "$AHEAD" -gt 0 ]; then
      CASE="STOP"
      WHY="$BASE has $AHEAD commit(s) that are not on origin/$BASE -- move them to a branch by hand"
    elif [ "$DIRTY" -gt 0 ]; then
      CASE="A_NEW_BRANCH"
    else
      CASE="C"
    fi
  elif [ "$DIRTY" -gt 0 ]; then
    CASE="A"
  elif [ "$AHEAD" -eq 0 ]; then
    CASE="B"
  else
    # Clean, with commits -- unless those commits are exactly a PR that was
    # already squash-merged. Squash commits are new SHAs, so git alone cannot
    # tell; the forge can, and only an exact head match counts. A forge that
    # cannot be asked makes this case A, and ship says why.
    if [ $offline -eq 0 ] && { forge_init || can_read_github; }; then MERGED_PR="$(pr_merged_for_head)"; fi
    if [ -n "$MERGED_PR" ]; then CASE="B_MERGED"; else CASE="A"; fi
  fi

  # Decided here, not in ship, so `status` already says STOP -- before Claude
  # reads the diff, and before it has any reason to open the file.
  if [ "$CASE" = "A" ] || [ "$CASE" = "A_NEW_BRANCH" ]; then
    WHY="$(new_files_problem)"
    [ -z "$WHY" ] || CASE="STOP"
  fi
}

# Guard what `git add -A` would pick up. Prints the first problem, or nothing.
# Only NEW files are checked: a tracked file is already in the repo, so
# committing a change to it exposes nothing new.
new_files_problem() {
  local list count path base size
  list="$(g ls-files --others --exclude-standard)"
  [ -n "$list" ] || return 0
  count="$(printf '%s\n' "$list" | wc -l | tr -d ' ')"
  if [ "$count" -gt "$MAX_NEW_FILES" ]; then
    echo "$count new untracked files -- check .gitignore (build output? node_modules?)"
    return 0
  fi
  while IFS= read -r path; do
    base="${path##*/}"
    case "$base" in
      .env.example|.env.sample|.env.template) ;;
      .env|.env.*|*.pem|*.key|*.p12|*.pfx|*.agekey|keys.txt|id_rsa*|id_ed25519*|id_ecdsa*|\
      *credentials*.json|serviceAccountKey.json|*.tfstate|*.tfstate.backup|.npmrc|.pypirc|.netrc)
        echo "new file '$path' looks like a secret -- add it to .gitignore, or commit it by hand"
        return 0 ;;
    esac
    if [ -f "$REPO/$path" ]; then
      size="$(wc -c < "$REPO/$path" | tr -d ' ')"
      if [ "$size" -gt "$MAX_NEW_FILE_BYTES" ]; then
        echo "new file '$path' is $size bytes -- too big to commit without a look"
        return 0
      fi
    fi
  done <<EOF
$list
EOF
}

# ---------------------------------------------------------------------------
# the forge (see FORGES at the top)

FORGE=""
FORGE_NAME=""
FORGE_READY=0
FORGE_PROBLEM=""
FORGE_CFG_PROBLEM=""
CARD=""
NEEDS_CARD=0
GIT_OVER_HTTPS=0
GIT_HTTPS=""
CF_ACCESS=0
CF_JWT=""
CF_PROBLEM=""
PR_URL=""
PR_NUM=""

# origin as ORIGIN_HOST, ORIGIN_OWNER and ORIGIN_NAME. Takes
# ssh://user@host:port/owner/repo.git, user@host:owner/repo.git and
# http(s)://[user@]host[:port]/[prefix/]owner/repo(.git). git has already
# applied any url.*.insteadOf.
parse_origin() {
  local url rest path
  # As written in the config: what a url.*.insteadOf must match (see gn).
  ORIGIN_URL="$(g config --get remote.origin.url)"
  url="$(g remote get-url origin)"
  case "$url" in
    *://*) rest="${url#*://}"; ORIGIN_HOST="${rest%%/*}"; path="${rest#*/}" ;;
    *:*) ORIGIN_HOST="${url%%:*}"; path="${url#*:}" ;;
    *) ORIGIN_HOST=""; path="" ;;
  esac
  ORIGIN_HOST="${ORIGIN_HOST##*@}"
  ORIGIN_HOST="${ORIGIN_HOST%%:*}"
  path="${path%/}"
  path="${path%.git}"
  ORIGIN_NAME="${path##*/}"
  ORIGIN_OWNER=""
  case "$path" in */*) path="${path%/*}"; ORIGIN_OWNER="${path##*/}" ;; esac
}

forge_cfg() {
  g config --get-urlmatch "git-pr.$1" "https://$ORIGIN_HOST/$ORIGIN_OWNER/$ORIGIN_NAME" 2>/dev/null
}

forge_cfg_true() {
  [ "$(g config --type=bool --get-urlmatch "git-pr.$1" "https://$ORIGIN_HOST/$ORIGIN_OWNER/$ORIGIN_NAME" 2>/dev/null)" = "true" ]
}

# What git config says about origin's forge. Local: it asks nobody. Sets FORGE
# and FORGE_NAME, GIT_OVER_HTTPS, CARD (the control-run name, if any) and
# NEEDS_CARD: the token opens only through control-run, and this process was
# not started through it.
forge_config() {
  local f
  parse_origin
  f="$(forge_cfg forge)"
  case "$f" in
    "" | github)
      FORGE=github
      FORGE_NAME=GitHub
      CARD="$(forge_cfg controlRun)"
      [ -n "$CARD" ] || return 0
      GH_CARD_TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
      unset GH_TOKEN GITHUB_TOKEN
      [ -n "$GH_CARD_TOKEN" ] || NEEDS_CARD=1
      return 0
      ;;
    forgejo) FORGE=forgejo; FORGE_NAME=Forgejo ;;
    gitea) FORGE=forgejo; FORGE_NAME=Gitea ;;
    *)
      FORGE_CFG_PROBLEM="git config git-pr.forge is '$f' -- this skill knows github, forgejo and gitea"
      return 0
      ;;
  esac
  CARD="$(forge_cfg controlRun)"
  if [ -n "$CARD" ] && [ -z "$FJ_TOKEN" ]; then NEEDS_CARD=1; fi
  if forge_cfg_true gitOverHttps; then GIT_OVER_HTTPS=1; fi
  if forge_cfg_true cloudflareAccess; then CF_ACCESS=1; fi
}

# A JWT and nothing else: three dot-separated runs of base64url. Anything else
# (an error text, a line break) must never become a header.
cf_jwt_ok() {
  case "$CF_JWT" in
    '' | *[!A-Za-z0-9._-]*) return 1 ;;
    *.*.*) return 0 ;;
    *) return 1 ;;
  esac
}

# The Cloudflare Access login of the person at this machine, for the url $1:
# sets CF_JWT, or CF_PROBLEM. See CLOUDFLARE ACCESS. `cloudflared access login`
# prints the login on stdout, so that goes nowhere; the script reads it back
# with `access token`.
cf_login() {
  local u="$1" pid i=0
  CF_JWT=""
  if ! command -v cloudflared >/dev/null 2>&1; then
    CF_PROBLEM="git-pr.cloudflareAccess is set, but cloudflared is not installed"
    return 1
  fi
  CF_JWT="$(cloudflared access token --app "$u" 2>/dev/null)" || CF_JWT=""
  ! cf_jwt_ok || return 0

  echo "git-pr: Cloudflare Access wants a sign-in for $u -- the browser opens; waiting up to ${CF_LOGIN_WAIT}s" >&2
  cloudflared access login "$u" >/dev/null 2>&1 &
  pid=$!
  while kill -0 "$pid" 2>/dev/null && [ "$i" -lt "$CF_LOGIN_WAIT" ]; do
    sleep 1
    i=$((i + 1))
  done
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
    wait "$pid" 2>/dev/null
    CF_JWT=""
    CF_PROBLEM="nobody finished the Cloudflare Access sign-in in ${CF_LOGIN_WAIT}s -- sign in with: cloudflared access login $u"
    return 1
  fi
  wait "$pid" 2>/dev/null
  CF_JWT="$(cloudflared access token --app "$u" 2>/dev/null)" || CF_JWT=""
  if ! cf_jwt_ok; then
    CF_JWT=""
    CF_PROBLEM="cloudflared has no Cloudflare Access login for it -- sign in with: cloudflared access login $u"
    return 1
  fi
}

# The STOP for a command that needs the token and was started without the card.
card_hint() {
  echo "the $FORGE_NAME token for $ORIGIN_HOST opens only through control-run -- run this step as: control-run --why \"<what it does, and why now>\" $CARD -- $SELF $CMD $REPO"
}

# Can the forge see this repo? Sets what that forge's calls need; on failure
# FORGE_PROBLEM says why, ready for a STOP. Runs once: the first answer stands
# for the rest of the command.
forge_init() {
  [ $FORGE_READY -eq 0 ] || return 0
  if [ -z "$FORGE" ]; then
    FORGE_PROBLEM="$FORGE_CFG_PROBLEM"
    return 1
  fi
  if [ $NEEDS_CARD -eq 1 ]; then
    FORGE_PROBLEM="$(card_hint)"
    return 1
  fi
  "${FORGE}_init" || return 1
  FORGE_READY=1
}

# Without the card: the everyday GitHub login can still read, if it sees the
# repo. For questions only.
can_read_github() {
  [ "$FORGE" = "github" ] && [ $NEEDS_CARD -eq 1 ] && github_init
}

# git, for the commands that talk to origin: fetch, push, ls-remote. With
# gitOverHttps, and on GitHub with the token of a card, they go to the forge's https address instead, whatever origin
# says, and the token reaches git through a pipe: a credential helper, for
# that address only, reads it from descriptor 9. Any other helper (a keychain)
# is switched off, so the token is stored nowhere. See THE TOKEN. A Cloudflare
# Access login goes along as a header, for that address only.
gn() {
  if [ -z "$GIT_HTTPS" ]; then
    git -C "$REPO" "$@"
    return
  fi
  (
    case "$GIT_HTTPS" in
      https://*)
        if [ -n "$CF_JWT" ]; then
          n="${GIT_CONFIG_COUNT:-0}"
          export "GIT_CONFIG_KEY_$n=http.$GIT_HTTPS/.extraHeader" "GIT_CONFIG_VALUE_$n=cf-access-token: $CF_JWT"
          export GIT_CONFIG_COUNT=$((n + 1))
        fi
        ;;
    esac
    export GIT_TERMINAL_PROMPT=0
    # A repo that was renamed on GitHub answers with a redirect; git's default
    # follows the first one. A forge from git config gets none.
    redirects=false
    [ -z "$GH_CARD_TOKEN" ] || redirects=initial
    exec git -C "$REPO" \
      -c "url.$GIT_HTTPS/$ORIGIN_OWNER/$ORIGIN_NAME.git.insteadOf=$ORIGIN_URL" \
      -c "http.followRedirects=$redirects" \
      -c credential.helper= \
      -c "credential.$GIT_HTTPS.helper="'!f() { test "$1" = get && cat <&9; return 0; }; f' \
      "$@" 9< <(printf 'username=git-pr\npassword=%s\n' "${GH_CARD_TOKEN:-$FJ_TOKEN}")
  )
}

github_init() {
  # type -P: the function gh, above, is always there.
  if ! type -P gh >/dev/null; then
    FORGE_PROBLEM="gh is not installed -- https://cli.github.com"
    return 1
  fi
  REPO_NWO="$(cd "$REPO" && gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null)"
  if [ -n "$REPO_NWO" ]; then
    # With the token of a card, git too goes to GitHub with it (see gn).
    if [ -n "$GH_CARD_TOKEN" ] && [ "$ORIGIN_HOST" = "github.com" ]; then GIT_HTTPS="https://github.com"; fi
    return 0
  fi
  FORGE_PROBLEM="gh cannot see this repo on GitHub -- run: gh auth status"
  case "$ORIGIN_HOST" in
    "" | github.com) ;;
    *) FORGE_PROBLEM="$FORGE_PROBLEM. If $ORIGIN_HOST runs Forgejo or Gitea, say so once: git config --global git-pr.https://$ORIGIN_HOST.forge forgejo" ;;
  esac
  return 1
}

# The first URL from git-pr.url whose API answers, with the token, as
# Forgejo/Gitea. Then the repo must be visible to that token.
forgejo_init() {
  local urls u why=""
  command -v curl >/dev/null 2>&1 || { FORGE_PROBLEM="curl is not installed"; return 1; }
  command -v jq >/dev/null 2>&1 || { FORGE_PROBLEM="jq is not installed -- it reads the $FORGE_NAME API's answers"; return 1; }
  if [ -z "$ORIGIN_HOST" ] || [ -z "$ORIGIN_OWNER" ]; then
    FORGE_PROBLEM="cannot read host, owner and repo from origin ($(g remote get-url origin))"
    return 1
  fi
  if [ -z "$FJ_TOKEN" ]; then
    FORGE_PROBLEM="no $FORGE_NAME token -- put an access token for $ORIGIN_HOST (scopes write:repository, read:user) in FORGEJO_TOKEN (or GITEA_TOKEN)"
    return 1
  fi
  API_OUT="$(mktemp "${TMPDIR:-/tmp}/git-pr-api.XXXXXX")" || { FORGE_PROBLEM="mktemp failed"; return 1; }
  API_IN="$(mktemp "${TMPDIR:-/tmp}/git-pr-api.XXXXXX")" || { FORGE_PROBLEM="mktemp failed"; return 1; }
  TMP_FILES="$TMP_FILES $API_OUT $API_IN"

  urls="$(forge_cfg url)"
  [ -n "$urls" ] || urls="https://$ORIGIN_HOST"
  API=""
  for u in $urls; do
    u="${u%/}"
    case "$u" in
      https://* | http://127.0.0.1 | http://127.0.0.1:* | http://localhost | http://localhost:*) ;;
      http://*)
        if ! forge_cfg_true allowHttp; then
          why="$why; $u: plain http would send the token as clear text -- use https, or accept it with git-pr.allowHttp true"
          continue
        fi
        ;;
      *) why="$why; $u: not an http(s) URL"; continue ;;
    esac
    # One login per url: a login for one address is never sent to another.
    CF_JWT=""
    if [ $CF_ACCESS -eq 1 ]; then
      case "$u" in
        https://*)
          if ! cf_login "$u"; then
            why="$why; $u: $CF_PROBLEM"
            continue
          fi
          ;;
      esac
    fi
    API="$u/api/v1"
    api GET /version
    case "$API_CODE" in
      200)
        [ -z "$(api_json -r '.version // empty')" ] || break
        why="$why; $u: answers, but not as Forgejo or Gitea"
        ;;
      000) why="$why; $u: no answer" ;;
      30?)
        if [ -n "$CF_JWT" ]; then
          why="$why; $u: HTTP $API_CODE, a redirect -- Cloudflare Access did not take the login from cloudflared"
        else
          why="$why; $u: HTTP $API_CODE, a redirect -- a login page in front of it (for Cloudflare Access: git config git-pr.cloudflareAccess true)"
        fi
        ;;
      401 | 403) why="$why; $u: HTTP $API_CODE, the token was refused" ;;
      *) why="$why; $u: HTTP $API_CODE" ;;
    esac
    API=""
  done
  if [ -z "$API" ]; then
    FORGE_PROBLEM="cannot reach the $FORGE_NAME API for $ORIGIN_HOST -- ${why#; }"
    return 1
  fi
  REPO_API="/repos/$ORIGIN_OWNER/$ORIGIN_NAME"
  api GET "$REPO_API"
  if [ "$API_CODE" != 200 ]; then
    FORGE_PROBLEM="$FORGE_NAME at ${API%/api/v1} cannot see $ORIGIN_OWNER/$ORIGIN_NAME (HTTP $API_CODE) -- does the token reach that repo?"
    return 1
  fi
  [ $GIT_OVER_HTTPS -eq 0 ] || GIT_HTTPS="${API%/api/v1}"
}

# One Forgejo API call: sets API_CODE (000 when nothing answered) and leaves
# the answer in $API_OUT. The headers go in on stdin, so the token never shows
# on a command line (ps). No redirect is followed: the token goes only to a URL
# from git config.
api() {
  local method="$1" path="$2" data="${3:-}"
  : >"$API_OUT"
  [ -z "$data" ] || printf '%s' "$data" >"$API_IN"
  API_CODE="$(api_headers | curl -sS --connect-timeout 4 --max-time 60 -o "$API_OUT" -w '%{http_code}' \
    -X "$method" -H @- ${data:+--data-binary "@$API_IN"} "$API$path" 2>/dev/null)" || :
  [ -n "$API_CODE" ] || API_CODE=000
}

api_headers() {
  printf 'Authorization: token %s\n' "$FJ_TOKEN"
  printf 'Accept: application/json\nContent-Type: application/json\n'
  case "$API" in
    https://*) [ -z "$CF_JWT" ] || printf 'cf-access-token: %s\n' "$CF_JWT" ;;
  esac
}

api_json() { jq "$@" <"$API_OUT" 2>/dev/null; }

# The API's own words for a failed call, for a STOP.
api_error() {
  local m
  m="$(api_json -r '.message // empty')"
  [ -n "$m" ] || m="$(head -c 300 "$API_OUT")"
  printf 'HTTP %s: %s\n' "$API_CODE" "$m"
}

# The newest PR in state $1 (open | closed) that passes the jq test $2, which
# can use $head (CUR), $base (BASE) and $sha (HEAD_SHA). Prints
# "<number> <url>". A head from a fork never counts.
fj_find_pr() {
  local state="$1" test="$2" page=1 hit n
  while [ $page -le 10 ]; do
    api GET "$REPO_API/pulls?state=$state&sort=recentupdate&limit=50&page=$page"
    [ "$API_CODE" = 200 ] || return 0
    hit="$(api_json -r --arg head "$CUR" --arg base "$BASE" --arg sha "$HEAD_SHA" \
      "[.[] | select(.head.repo_id == .base.repo_id and ($test))][0] // empty | \"\(.number) \(.html_url)\"")"
    if [ -n "$hit" ]; then
      echo "$hit"
      return 0
    fi
    n="$(api_json 'length')"
    [ "${n:-0}" -ge 50 ] || return 0
    page=$((page + 1))
  done
}

# The number of an already merged PR whose head is exactly HEAD_SHA.
pr_merged_for_head() {
  case "$FORGE" in
    github)
      gh pr list -R "$REPO_NWO" --head "$CUR" --state merged --limit 20 \
        --json number,headRefOid -q ".[] | select(.headRefOid == \"$HEAD_SHA\") | .number" 2>/dev/null | head -n 1
      ;;
    forgejo)
      # Once the merge deleted the branch, Forgejo names the head
      # refs/pull/<n>/head instead; the exact SHA is what counts.
      fj_find_pr closed '.merged == true and .head.sha == $sha
        and (.head.ref == $head or (.head.ref | startswith("refs/pull/")))' | cut -d' ' -f1
      ;;
  esac
}

# The open PR from CUR into BASE: sets PR_URL (shown) and PR_NUM (used in
# calls), or leaves both empty.
pr_find_open() {
  local hit
  PR_URL=""
  PR_NUM=""
  case "$FORGE" in
    github)
      PR_URL="$(gh pr list -R "$REPO_NWO" --head "$CUR" --base "$BASE" --state open --limit 1 --json url -q '.[0].url // empty' 2>/dev/null)"
      PR_NUM="$PR_URL"
      ;;
    forgejo)
      hit="$(fj_find_pr open '.head.ref == $head and .base.ref == $base')"
      [ -z "$hit" ] || { PR_NUM="${hit%% *}"; PR_URL="${hit#* }"; }
      ;;
  esac
}

# A new PR from CUR into BASE, titled TITLE, with BODY_FILE as its body and
# assigned to the token's owner. Sets PR_URL and PR_NUM, or STOPs.
pr_create() {
  local out me
  case "$FORGE" in
    github)
      out="$(gh pr create -R "$REPO_NWO" --base "$BASE" --head "$CUR" --title "$TITLE" --body-file "$BODY_FILE" --assignee @me 2>&1)" \
        || { tail_of "$out"; stop "gh pr create failed -- $CUR is pushed, no PR was made"; }
      PR_URL="$(printf '%s\n' "$out" | grep -Eo 'https://[^ ]+/pull/[0-9]+' | tail -n 1)"
      [ -n "$PR_URL" ] || { tail_of "$out"; stop "gh pr create printed no PR URL"; }
      PR_NUM="$PR_URL"
      ;;
    forgejo)
      # Without read:user there is no login to assign: the PR is made anyway.
      me=""
      api GET /user
      [ "$API_CODE" != 200 ] || me="$(api_json -r '.login // empty')"
      api POST "$REPO_API/pulls" "$(jq -n --arg t "$TITLE" --rawfile b "$BODY_FILE" --arg h "$CUR" --arg base "$BASE" --arg me "$me" \
        '{title: $t, body: $b, head: $h, base: $base} + (if $me == "" then {} else {assignees: [$me]} end)')"
      [ "$API_CODE" = 201 ] || { tail_of "$(api_error)"; stop "$FORGE_NAME did not create the PR -- $CUR is pushed, no PR was made"; }
      PR_NUM="$(api_json -r '.number // empty')"
      PR_URL="$(api_json -r '.html_url // empty')"
      [ -n "$PR_NUM" ] && [ -n "$PR_URL" ] || stop "$FORGE_NAME answered the PR create without a number or URL -- check $CUR"
      ;;
  esac
}

# The PR's head commit.
pr_head() {
  case "$FORGE" in
    github) gh pr view "$PR_URL" --json headRefOid -q .headRefOid 2>/dev/null ;;
    forgejo)
      api GET "$REPO_API/pulls/$PR_NUM"
      [ "$API_CODE" != 200 ] || api_json -r '.head.sha // empty'
      ;;
  esac
}

# MERGEABLE, CONFLICTING or UNKNOWN (still being worked out). Forgejo answers
# a yes/no that is also "no" while it checks, so its "no" is UNKNOWN, and the
# merge call itself has the last word.
pr_mergeable() {
  case "$FORGE" in
    github) gh pr view "$PR_URL" --json mergeable -q .mergeable 2>/dev/null ;;
    forgejo)
      api GET "$REPO_API/pulls/$PR_NUM"
      if [ "$API_CODE" = 200 ] && [ "$(api_json -r '.mergeable')" = true ]; then echo MERGEABLE; else echo UNKNOWN; fi
      ;;
  esac
}

# MERGED, or the state the forge reports.
pr_state() {
  case "$FORGE" in
    github) gh pr view "$PR_URL" --json state -q .state 2>/dev/null ;;
    forgejo)
      api GET "$REPO_API/pulls/$PR_NUM"
      [ "$API_CODE" = 200 ] || { echo "unknown (HTTP $API_CODE)"; return 0; }
      api_json -r 'if .merged then "MERGED" else .state end'
      ;;
  esac
}

# Squash-merge the PR at exactly SHA and delete its branch on the forge.
# Returns 0 when merged, 10 when the merge is left to the forge (auto-merge:
# checks or reviews gate it), 1 when refused -- MERGE_ERR says why. A head that
# moved after our push is refused by the forge itself (match-head-commit /
# head_commit_id). An admin override (--admin, force_merge) is never used.
pr_merge() {
  local out out2 body
  MERGE_ERR=""
  case "$FORGE" in
    github)
      # -R keeps gh away from the local checkout (it only deletes the remote
      # branch).
      if out="$(gh pr merge "$PR_URL" -R "$REPO_NWO" --squash --delete-branch --match-head-commit "$SHA" 2>&1)"; then
        return 0
      elif out2="$(gh pr merge "$PR_URL" -R "$REPO_NWO" --auto --squash --delete-branch --match-head-commit "$SHA" 2>&1)"; then
        return 10
      fi
      MERGE_ERR="$(tail_of "$out"; tail_of "$out2")"
      return 1
      ;;
    forgejo)
      body="$(jq -n --arg sha "$SHA" '{Do: "squash", head_commit_id: $sha, delete_branch_after_merge: true}')"
      api POST "$REPO_API/pulls/$PR_NUM/merge" "$body"
      [ "$API_CODE" != 200 ] || return 0
      out="$(api_error)"
      # merge_when_checks_succeed: 201 = scheduled, 200 = it merged right away.
      api POST "$REPO_API/pulls/$PR_NUM/merge" "$(printf '%s' "$body" | jq -c '. + {merge_when_checks_succeed: true}')"
      case "$API_CODE" in
        200) return 0 ;;
        201) return 10 ;;
      esac
      out2="$(api_error)"
      # A run before this one may have scheduled it already.
      case "$out2" in *[Ss]cheduled*) return 10 ;; esac
      MERGE_ERR="$(tail_of "$out"; tail_of "$out2")"
      return 1
      ;;
  esac
}

# ---------------------------------------------------------------------------
# conflicts

# The commit `ship` would push: HEAD, or -- with uncommitted work -- HEAD plus
# that work, built in a throwaway index. The real index, the working tree and
# every ref stay untouched; only unreferenced objects are written.
tip_with_worktree() {
  local dir tree
  if [ "$DIRTY" -eq 0 ]; then
    g rev-parse HEAD
    return
  fi
  dir="$(mktemp -d "${TMPDIR:-/tmp}/git-pr-idx.XXXXXX")" || return 1
  # A copy of the real index keeps git's stat cache, so only changed files are
  # hashed. No index yet: git starts an empty one.
  cp "$(g rev-parse --path-format=absolute --git-path index)" "$dir/index" 2>/dev/null
  if GIT_INDEX_FILE="$dir/index" git -C "$REPO" add -A >/dev/null 2>&1 \
    && tree="$(GIT_INDEX_FILE="$dir/index" git -C "$REPO" write-tree 2>/dev/null)"; then
    rm -rf "$dir"
    g commit-tree "$tree" -p HEAD -m "git-pr conflict probe" 2>/dev/null
    return
  fi
  rm -rf "$dir"
  return 1
}

# Would merging origin/BASE into commit $1 conflict? Sets N_CONFLICTS (a count,
# or "unknown") and CONFLICT_FILES (one path per line). Touches nothing:
# merge-tree merges in memory.
predict_conflicts() {
  local out rc
  N_CONFLICTS=0
  CONFLICT_FILES=""
  [ "$BEHIND" -gt 0 ] || return 0 # origin/BASE has nothing new to conflict with
  out="$(g -c core.quotePath=false merge-tree --write-tree --name-only --no-messages "origin/$BASE" "$1" 2>/dev/null)"
  rc=$?
  case $rc in
    0) ;;
    1)
      CONFLICT_FILES="$(printf '%s\n' "$out" | sed '1d;/^$/d')"
      N_CONFLICTS="$(printf '%s\n' "$CONFLICT_FILES" | sed '/^$/d' | wc -l | tr -d ' ')"
      ;;
    *) N_CONFLICTS="unknown" ;;
  esac
}

# Every unmerged path of the merge in progress, as "<kind> <path>". The kind
# says which side did what: "us" is the branch, "them" is origin/BASE.
unmerged() {
  # -z: plain porcelain quotes a path with a space in it.
  g status --porcelain -z --untracked-files=no | while IFS= read -r -d '' entry; do
    p="${entry:3}"
    case "${entry:0:2}" in
      UU) echo "both-modified $p" ;;
      AA) echo "both-added $p" ;;
      UD) echo "deleted-on-$BASE $p" ;;
      DU) echo "deleted-on-branch $p" ;;
      AU) echo "added-on-branch $p" ;;
      UA) echo "added-on-$BASE $p" ;;
      DD) echo "both-deleted $p" ;;
    esac
  done
}

# What the merge in progress needs: the conflicted files, and what each side
# changed in them since the branch forked -- enough to resolve with intent.
show_conflicts() {
  local list paths mb f
  list="$(unmerged)"
  paths="$(printf '%s\n' "$list" | sed '/^$/d;s/^[^ ]* //')"
  echo "CONFLICTS=$(printf '%s\n' "$paths" | sed '/^$/d' | wc -l | tr -d ' ')"
  printf '%s\n' "$list" | sed '/^$/d;s/^/CONFLICT /'
  [ -n "$paths" ] || return 0
  mb="$(g merge-base HEAD MERGE_HEAD)"
  echo
  echo "--- what $CUR changed in them since it forked from $BASE (first $CONFLICT_DIFF_LINES lines)"
  printf '%s\n' "$paths" | while IFS= read -r f; do g diff "$mb" HEAD -- "$f"; done | head -n "$CONFLICT_DIFF_LINES"
  echo
  echo "--- what origin/$BASE changed in them meanwhile (first $CONFLICT_DIFF_LINES lines)"
  printf '%s\n' "$paths" | while IFS= read -r f; do g diff "$mb" MERGE_HEAD -- "$f"; done | head -n "$CONFLICT_DIFF_LINES"
}

# ---------------------------------------------------------------------------
# getting back onto the base branch

# Bring the checked-out base branch up to origin/BASE as just fetched,
# fast-forward only. A diverged base is a STOP, never a reset. (The fetch is
# the caller's: one trip to origin, not a second one inside a `git pull`.)
pull_base() {
  local out
  out="$(g merge --ff-only "origin/$BASE" 2>&1)" || { tail_of "$out"; stop "git merge --ff-only origin/$BASE failed on $BASE"; }
}

# Check out the base branch and bring it up to origin/BASE. For the main
# checkout only -- a linked worktree goes through park_worktree instead.
back_to_base() {
  local out
  out="$(g checkout "$BASE" 2>&1)" || { tail_of "$out"; stop "git checkout $BASE failed"; }
  pull_base
}

# The checkout that has BASE checked out, if any.
base_holder() {
  g worktree list --porcelain | awk -v want="branch refs/heads/$BASE" '
    /^worktree / { p = substr($0, 10) }
    $0 == want   { print p; exit }'
}

# Fast-forward BASE where some other checkout -- normally the main checkout --
# has it, so the user's base is current. Prints what happened, for the RESULT
# line. Never a STOP: the PR is merged by then.
#
# Uncommitted edits there are someone's work in progress (another session's,
# typically) and are carried over, never overwritten. When git refuses the
# fast-forward because of them, a throwaway merge (merge-tree: no file, index
# or ref is touched) first proves that they re-apply cleanly on top of
# origin/BASE. Only then does it fast-forward with --autostash, git's own
# stash -> update -> re-apply, which keeps the stash if a re-apply ever fails.
# Staged edits come back unstaged. If the proof fails, nothing there changes
# and the note names the files.
update_base_holder() {
  local holder out snap files
  holder="$(base_holder)"
  if [ -z "$holder" ]; then
    echo "no checkout has $BASE checked out"
    return 0
  fi
  if out="$(git -C "$holder" merge --ff-only --quiet "origin/$BASE" 2>&1)"; then
    echo "$BASE fast-forwarded in $holder"
    return 0
  fi
  if ! git -C "$holder" merge-base --is-ancestor HEAD "origin/$BASE" 2>/dev/null; then
    echo "$BASE NOT updated in $holder -- it has commits that are not on origin/$BASE"
    return 0
  fi
  # A commit of the tracked edits, made without touching the checkout. Empty
  # when nothing tracked is edited -- then something else is in the way
  # (an untracked file the update would overwrite, say), and that is the owner's.
  snap="$(git -C "$holder" stash create 2>/dev/null)"
  if [ -z "$snap" ]; then
    echo "$BASE NOT updated in $holder -- $(one_line "$out")"
    return 0
  fi
  files="$(git -C "$holder" -c core.quotePath=false diff --name-only HEAD | tr '\n' ' ' | sed 's/ $//')"
  # Line 1 is the merged tree; the lines after it name the conflicted files.
  if ! out="$(git -C "$holder" -c core.quotePath=false merge-tree --write-tree --name-only --no-messages \
      --merge-base HEAD "origin/$BASE" "$snap" 2>&1)"; then
    out="$(printf '%s\n' "$out" | sed '1d' | sort -u | tr '\n' ' ' | sed 's/ $//')"
    echo "$BASE NOT updated in $holder -- uncommitted edits there conflict with the new commits on $BASE in: ${out:-unknown files}; nothing there was touched"
    return 0
  fi
  if out="$(git -C "$holder" merge --ff-only --autostash "origin/$BASE" 2>&1)" \
    && [ -z "$(git -C "$holder" diff --name-only --diff-filter=U)" ] \
    && ! printf '%s\n' "$out" | grep -q 'safe in the stash'; then
    echo "$BASE fast-forwarded in $holder, its uncommitted edits to $files carried over unchanged"
  else
    echo "$BASE NOT cleanly updated in $holder -- $(one_line "$out") -- any edit git could not re-apply is in its git stash list"
  fi
}

# A linked worktree parked on origin/BASE with nothing in it but ignored files
# holds no work: its commits are on origin/BASE, and a branch it had is kept or
# deleted by the caller. Removing it loses nothing, so the skill ends the
# session's stay there (ExitWorktree remove) -- the user lands in the main
# checkout, on the BASE that was just updated.
exit_worktree_hint() {
  [ $IS_WORKTREE -eq 1 ] || return 0
  g symbolic-ref --quiet HEAD >/dev/null 2>&1 && return 0
  g merge-base --is-ancestor HEAD "origin/$BASE" 2>/dev/null || return 0
  [ -z "$(g status --porcelain --untracked-files=all)" ] || return 0
  echo "EXIT_WORKTREE=remove"
}

# A linked worktree after its branch is merged: update BASE where it lives,
# move this worktree onto origin/BASE (detached), and delete the branch when $1
# says it is safe. The tree is clean here: everything was committed.
park_worktree() {
  local safe="$1" what="$2" note out kept
  note="$(update_base_holder)"
  out="$(g checkout --quiet --detach "origin/$BASE" 2>&1)" \
    || { tail_of "$out"; stop "git checkout --detach origin/$BASE failed -- $what; $note"; }
  if [ "$safe" = "yes" ] && g branch -D "$CUR" >/dev/null 2>&1; then
    kept="deleted $CUR"
  else
    kept="kept local $CUR (its tip is not the merged commit)"
  fi
  echo "RESULT: $what -- $note; this worktree is now on origin/$BASE (detached), $kept"
  exit_worktree_hint
}

# ---------------------------------------------------------------------------
# status: read-only apart from the fetch (and the unreferenced probe commit)

print_state() {
  echo "REPO=$REPO"
  if [ $IS_WORKTREE -eq 1 ]; then
    echo "WORKTREE=yes ($BASE is checked out in: $(base_holder))"
  else
    echo "WORKTREE=no"
  fi
  echo "BASE=$BASE"
  echo "BRANCH=$CUR"
  echo "CHANGED_FILES=$DIRTY"
  echo "COMMITS_AHEAD=$AHEAD"
  echo "COMMITS_BEHIND=$BEHIND"
  if [ $FORGE_READY -eq 1 ]; then
    case "$FORGE" in
      github) echo "FORGE=GitHub ($REPO_NWO)" ;;
      *) echo "FORGE=$FORGE_NAME (${API%/api/v1}, $ORIGIN_OWNER/$ORIGIN_NAME)" ;;
    esac
  fi
  [ -n "$MERGED_PR" ] && echo "MERGED_PR=$MERGED_PR"
  if [ $NEEDS_CARD -eq 1 ]; then
    echo "CONTROL_RUN=$CARD"
    [ "$FETCHED" = "yes" ] || echo "FETCHED=no (origin/$BASE is as old as the last fetch; ship and sync fetch first)"
  fi
  echo "CASE=$CASE"
  [ "$CASE" = "STOP" ] && echo "WHY=$WHY"
  return 0
}

# Local, and before any command runs: which forge, and does its token need the
# card?
forge_config

if [ "$CMD" = "status" ]; then
  # A token behind control-run is not here yet. Then status asks nobody: over
  # https the fetch needs that token too, and a touch is for the one card.
  if [ $NEEDS_CARD -eq 1 ] && [ $GIT_OVER_HTTPS -eq 1 ]; then read_state nofetch; else read_state; fi
  # Work to ship needs the forge: a forge that cannot be reached is a STOP now,
  # before the merge question is asked for nothing. (Not in read_state: abort
  # is local and must work without it.) Behind the card it is ship that finds out.
  case "$CASE" in
    A | A_NEW_BRANCH | RESOLVING)
      if [ -z "$FORGE" ] || [ $NEEDS_CARD -eq 0 ]; then
        forge_init || { CASE="STOP"; WHY="$FORGE_PROBLEM"; }
      fi
      ;;
  esac
  print_state
  if [ "$CASE" = "A" ] || [ "$CASE" = "A_NEW_BRANCH" ]; then
    if tip="$(tip_with_worktree)"; then predict_conflicts "$tip"; else N_CONFLICTS="unknown"; fi
    echo "CONFLICTS=$N_CONFLICTS"
    [ -z "$CONFLICT_FILES" ] || printf '%s\n' "$CONFLICT_FILES" | sed 's/^/CONFLICT /'
    echo
    echo "--- git status --short"
    g status --short --untracked-files=all | head -n 100
    echo
    echo "--- commits not on origin/$BASE"
    g log --oneline "origin/$BASE..HEAD" | head -n 30
    echo
    echo "--- diff against origin/$BASE (first $DIFF_LINES lines; untracked files are listed above, not shown)"
    g diff --stat "origin/$BASE"
    g diff "origin/$BASE" | head -n "$DIFF_LINES"
  elif [ "$CASE" = "RESOLVING" ]; then
    show_conflicts
  fi
  exit 0
fi

# ---------------------------------------------------------------------------
# sync: cases B, B_MERGED and C -- nothing to ship, get back to base and pull

# Everything below this point but `commit` and `abort` talks to origin and to
# the forge.
case "$CMD" in
  sync)
    # On GitHub a sync only reads, and read_state asks for the card if it must.
    [ $NEEDS_CARD -eq 0 ] || [ "$FORGE" = "github" ] || stop "$(card_hint)"
    ;;
  ship | continue) [ $NEEDS_CARD -eq 0 ] || stop "$(card_hint)" ;;
esac

# After read_state. Also where `ship` lands when the fetch shows that nothing
# is left to ship (the branch was merged on the forge meanwhile).
do_sync() {
  case "$CASE" in
    C)
      if [ $DETACHED -eq 1 ]; then
        note="$(update_base_holder)"
        out="$(g checkout --quiet --detach "origin/$BASE" 2>&1)" \
          || { tail_of "$out"; stop "git checkout --detach origin/$BASE failed"; }
        echo "RESULT: on origin/$BASE (detached) -- $note"
        exit_worktree_hint
      else
        pull_base
        echo "RESULT: on $BASE, pulled"
      fi
      ;;
    B)
      if [ $IS_WORKTREE -eq 1 ]; then
        # Nothing on the branch yet: it stays -- it is this worktree's name --
        # and only catches up with origin/BASE.
        note="$(update_base_holder)"
        out="$(g merge --ff-only --quiet "origin/$BASE" 2>&1)" \
          || { tail_of "$out"; stop "git merge --ff-only origin/$BASE failed on $CUR"; }
        echo "RESULT: no changes on $CUR -- $note; $CUR fast-forwarded to origin/$BASE"
        exit 0
      fi
      back_to_base
      # -d, not -D: git refuses if the branch has anything not merged.
      if g branch -d "$CUR" >/dev/null 2>&1; then
        echo "RESULT: no changes on $CUR -- back on $BASE, pulled, deleted local $CUR"
      else
        echo "RESULT: no changes on $CUR -- back on $BASE, pulled, kept local $CUR (git says it is not fully merged)"
      fi
      ;;
    B_MERGED)
      # Safe to force-delete: its exact head commit is PR #$MERGED_PR, already squash-merged.
      if [ $IS_WORKTREE -eq 1 ]; then
        park_worktree yes "$CUR was already merged in PR #$MERGED_PR"
        exit 0
      fi
      back_to_base
      g branch -D "$CUR" >/dev/null 2>&1
      echo "RESULT: $CUR was already merged in PR #$MERGED_PR -- back on $BASE, pulled, deleted local $CUR"
      ;;
    A|A_NEW_BRANCH)
      stop "there is work to ship on $CUR -- use: ship"
      ;;
    RESOLVING)
      stop "a merge of origin/$BASE into $CUR is waiting for its conflicts -- use: continue, or abort"
      ;;
    *)
      stop "$WHY"
      ;;
  esac
}

if [ "$CMD" = "sync" ]; then
  read_state
  do_sync
  exit 0
fi

# ---------------------------------------------------------------------------
# abort: back out of the base merge that ship started. Local.

if [ "$CMD" = "abort" ]; then
  read_state nofetch
  [ "$CASE" = "RESOLVING" ] || stop "there is no merge of origin/$BASE into a feature branch to abort"
  out="$(g merge --abort 2>&1)" || { tail_of "$out"; stop "git merge --abort failed"; }
  echo "RESULT: merge of origin/$BASE into $CUR aborted -- $CUR is as it was pushed; its PR is open and still conflicts"
  exit 0
fi

# ---------------------------------------------------------------------------
# ship and continue: commit, push, PR, squash-merge, back to base

# Push $CUR, plain -- never forced.
push_branch() {
  local out
  out="$(gn push -u origin "$CUR" 2>&1)" || { tail_of "$out"; stop "git push origin $CUR was rejected -- nothing was forced"; }
}

# The message: line 1 is the commit subject and the PR title, the rest the PR
# body. `commit` keeps it in the git dir (never in the working tree) for a
# later `ship`. Sets MSG_FILE and TITLE; MSG_FILE stays empty when there is none.
read_message() {
  local dir
  [ -n "$MSG_FILE" ] || return 0
  if [ "$MSG_FILE" = "-" ]; then
    MSG_FILE="$(mktemp "${TMPDIR:-/tmp}/git-pr-msg.XXXXXX")"
    TMP_FILES="$TMP_FILES $MSG_FILE"
    cat > "$MSG_FILE"
  else
    [ -f "$MSG_FILE" ] || stop "message file $MSG_FILE does not exist"
    dir="$(cd "$(dirname "$MSG_FILE")" && pwd -P)"
    case "$dir/" in
      "$REPO/"*) stop "message file $MSG_FILE is inside the repo -- git add -A would commit it. Pass the message on stdin: --message-file -" ;;
    esac
  fi
  message_title
}

message_title() {
  TITLE="$(sed -n '1p' "$MSG_FILE" | tr -d '\r' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
  [ -n "$TITLE" ] || stop "the first line of the message (the title) is empty"
}

# Cases A and A_NEW_BRANCH, after read_state: the checks, the new branch, the
# commit. $1 says how to ask origin whether the new branch's name is taken:
# "cached" looks only at what the last fetch saw.
branch_and_commit() {
  local out
  case "$CASE" in
    A) [ -z "$NEW_BRANCH" ] || stop "already on branch $CUR -- drop --new-branch" ;;
    A_NEW_BRANCH) [ -n "$NEW_BRANCH" ] || stop "on $CUR with uncommitted changes -- pass --new-branch <name>" ;;
  esac

  if [ "$CASE" = "A_NEW_BRANCH" ]; then
    git check-ref-format --branch "$NEW_BRANCH" >/dev/null 2>&1 || stop "'$NEW_BRANCH' is not a valid branch name"
    g show-ref --verify --quiet "refs/heads/$NEW_BRANCH" && stop "local branch $NEW_BRANCH already exists"
    if [ "$1" = "cached" ]; then
      g show-ref --verify --quiet "refs/remotes/origin/$NEW_BRANCH" && stop "branch $NEW_BRANCH already exists on origin"
    else
      gn ls-remote --exit-code --heads origin "$NEW_BRANCH" >/dev/null 2>&1 && stop "branch $NEW_BRANCH already exists on origin"
    fi
  fi

  # A remote branch with commits we do not have would need a force push. Never.
  if [ "$CASE" = "A" ] && g show-ref --verify --quiet "refs/remotes/origin/$CUR"; then
    g merge-base --is-ancestor "origin/$CUR" HEAD || stop "origin/$CUR has commits that are not in local $CUR -- pull them by hand"
  fi

  if [ "$CASE" = "A_NEW_BRANCH" ]; then
    out="$(g checkout -b "$NEW_BRANCH" 2>&1)" || { tail_of "$out"; stop "git checkout -b $NEW_BRANCH failed"; }
    CUR="$NEW_BRANCH"
    DETACHED=0
  fi

  if [ "$DIRTY" -gt 0 ]; then
    [ -n "$MSG_FILE" ] || stop "there are uncommitted changes on $CUR and no message for them -- run: commit"
    g add -A
    out="$(g commit -q -m "$TITLE" 2>&1)" || { tail_of "$out"; stop "git commit failed (a pre-commit hook?) -- the changes are staged on $CUR"; }
  fi
  SHA="$(g rev-parse HEAD)"
}

# Squash-merge PR_URL at exactly SHA, then get back onto the base branch.
merge_and_return() {
  local i rc mergeable state out
  # The forge can take a moment to see the push. Merge only the commit we pushed.
  i=0
  until [ "$(pr_head)" = "$SHA" ]; do
    i=$((i + 1))
    [ $i -le 15 ] || stop "after 30 s the PR head is still not $SHA -- not merging. The PR is open: $PR_URL"
    sleep 2
  done

  # ...and a moment more to work out whether it still merges cleanly. The
  # local check came first, but origin/BASE can move in between.
  i=0
  while :; do
    mergeable="$(pr_mergeable)"
    [ "$mergeable" = "UNKNOWN" ] || break
    i=$((i + 1))
    [ $i -le 15 ] || break
    sleep 2
  done
  [ "$mergeable" != "CONFLICTING" ] \
    || stop "$FORGE_NAME says $PR_URL conflicts with $BASE, though it did not here ($BASE moved?) -- run /git-pr again to resolve it"

  # Squash-merge exactly SHA. Auto-merge is the fallback when checks or
  # reviews gate the merge: the forge then merges only once they pass.
  pr_merge
  rc=$?
  case $rc in
    0) ;;
    10)
      echo "RESULT: auto-merge enabled on $PR_URL -- $FORGE_NAME merges it when checks and reviews pass. Still on $CUR."
      exit 0
      ;;
    *)
      printf '%s\n' "$MERGE_ERR"
      stop "$FORGE_NAME refused the merge (merge blocked?) -- the PR is open: $PR_URL"
      ;;
  esac

  state="$(pr_state)"
  [ "$state" = "MERGED" ] || stop "$FORGE_NAME reported success but the PR state is '$state' -- check $PR_URL"

  # Force-delete is safe only because the branch tip is exactly the merged PR head.
  SAFE=no
  if [ "$(g rev-parse "refs/heads/$CUR" 2>/dev/null)" = "$SHA" ] \
    && [ "$(pr_head)" = "$SHA" ]; then
    SAFE=yes
  fi

  # Back to base. The tree is clean: everything was committed above. One fetch
  # brings the squash commit and drops the remote branch the forge deleted.
  out="$(gn fetch --prune origin 2>&1)" \
    || { tail_of "$out"; stop "merged $PR_URL, but the git fetch after it failed -- run /git-pr again to get back onto $BASE"; }
  if [ $IS_WORKTREE -eq 1 ]; then
    park_worktree "$SAFE" "merged $PR_URL"
    exit 0
  fi
  back_to_base
  if [ "$SAFE" = "yes" ]; then
    g branch -D "$CUR" >/dev/null 2>&1
    echo "RESULT: merged $PR_URL -- back on $BASE, pulled, deleted $CUR"
  else
    echo "RESULT: merged $PR_URL -- back on $BASE, pulled, kept local $CUR (its tip is not the merged commit)"
  fi
  exit 0
}

[ "$CMD" = "commit" ] || [ "$CMD" = "ship" ] || [ "$CMD" = "continue" ] || usage

# The message `commit` kept, and the commit it belongs to. A message is used
# only for exactly that commit: an old one never names newer work.
kept_msg() { echo "$GITDIR/GIT_PR_MSG"; }

# --- commit: the local half of ship. It asks nobody, so it needs no token and
# no touch, and the commit hooks run before any token is in this process.

if [ "$CMD" = "commit" ]; then
  [ -n "$MSG_FILE" ] || stop "commit needs --message-file - (the message on stdin)"
  read_message
  read_state nofetch
  case "$CASE" in
    A | A_NEW_BRANCH) ;;
    RESOLVING) stop "a merge of origin/$BASE into $CUR is waiting for its conflicts -- use: continue, or abort" ;;
    B | C) stop "nothing to commit on $CUR -- use: sync" ;;
    *) stop "$WHY" ;;
  esac
  was_dirty="$DIRTY"
  branch_and_commit cached
  cp "$MSG_FILE" "$(kept_msg)" && printf '%s\n' "$SHA" > "$(kept_msg).head" \
    || stop "the commit is made, but its message could not be kept in $GITDIR -- run ship with --message-file -"
  if [ "$was_dirty" -gt 0 ]; then
    echo "RESULT: committed $(g rev-parse --short HEAD) on $CUR -- not pushed yet. Next: ship"
  else
    echo "RESULT: nothing new to commit on $CUR -- its $AHEAD commit(s) are not merged yet. Next: ship"
  fi
  exit 0
fi

# --- continue: the base merge is resolved -- commit it, push, merge the PR

if [ "$CMD" = "continue" ]; then
  read_state
  [ "$CASE" = "RESOLVING" ] || stop "there is no merge of origin/$BASE into a feature branch to continue"
  forge_init || stop "$FORGE_PROBLEM"

  # Every conflicted file must be resolved: no marker left. `=======` alone is
  # not checked -- it is also a Markdown heading underline.
  while IFS= read -r f; do
    [ -n "$f" ] && [ -f "$REPO/$f" ] || continue
    line="$(grep -nE '^(<<<<<<<|>>>>>>>|\|\|\|\|\|\|\|)( |$)' "$REPO/$f" | head -n 1 | cut -d: -f1)"
    [ -z "$line" ] || stop "conflict marker left in $f:$line -- resolve it, then continue (or abort)"
  done <<EOF
$(g -c core.quotePath=false diff --name-only --diff-filter=U)
EOF
  WHY="$(new_files_problem)"
  [ -z "$WHY" ] || stop "$WHY"

  g add -A
  out="$(g commit -q --no-edit 2>&1)" \
    || { tail_of "$out"; stop "git commit failed (a pre-commit hook?) -- the resolution is staged, the merge still in progress"; }
  SHA="$(g rev-parse HEAD)"
  push_branch

  pr_find_open
  [ -n "$PR_URL" ] || stop "the resolved merge is pushed, but $CUR has no open PR into $BASE -- run /git-pr again to open one"
  echo "PR: $PR_URL"
  if [ $NO_MERGE -eq 1 ]; then
    echo "RESULT: conflicts with $BASE resolved and pushed, PR open, not merged (--no-merge): $PR_URL -- still on $CUR"
    exit 0
  fi
  merge_and_return
fi

# --- ship: cases A and A_NEW_BRANCH -- push, PR, merge. It commits too, when
# it is given the message itself and `commit` did not run first.

read_message
read_state

case "$CASE" in
  A | A_NEW_BRANCH) ;;
  RESOLVING) stop "a merge of origin/$BASE into $CUR is waiting for its conflicts -- use: continue, or abort" ;;
  B | B_MERGED | C)
    # The fetch shows there is nothing left to ship: the branch was merged on
    # the forge meanwhile, or never had work.
    rm -f "$(kept_msg)" "$(kept_msg).head"
    do_sync
    exit 0
    ;;
  *) stop "$WHY" ;;
esac

forge_init || stop "$FORGE_PROBLEM"

# 1. commit -- nothing to do when `commit` ran first
branch_and_commit asked

if [ -z "$MSG_FILE" ] && [ "$(cat "$(kept_msg).head" 2>/dev/null)" = "$SHA" ] && [ -f "$(kept_msg)" ]; then
  MSG_FILE="$(kept_msg)"
  message_title
fi

# 2. push
push_branch

# 3. PR -- reuse an open one for this branch, else create it
pr_find_open
if [ -z "$PR_URL" ]; then
  [ -n "$MSG_FILE" ] || stop "$CUR is pushed, but there is no text for its PR -- run: commit, then ship again"
  BODY_FILE="$(mktemp "${TMPDIR:-/tmp}/git-pr-body.XXXXXX")"
  TMP_FILES="$TMP_FILES $BODY_FILE"
  sed '1d' "$MSG_FILE" | tr -d '\r' | sed '/./,$!d' > "$BODY_FILE"
  pr_create
fi
rm -f "$(kept_msg)" "$(kept_msg).head"
echo "PR: $PR_URL"

if [ $NO_MERGE -eq 1 ]; then
  echo "RESULT: PR open, not merged (--no-merge): $PR_URL -- still on $CUR"
  exit 0
fi

# 4. a PR that would conflict: merge origin/BASE into the branch here, where
# Claude can resolve it, then `continue`. The tree is clean (all committed and
# pushed), so `abort` can always get back to exactly this point.
predict_conflicts "$SHA"
if [ "$N_CONFLICTS" != "0" ] && [ "$N_CONFLICTS" != "unknown" ]; then
  if out="$(g merge --no-ff --no-edit "origin/$BASE" 2>&1)"; then
    # git's own merge got through after all (rerere, say): push that and go on.
    SHA="$(g rev-parse HEAD)"
    push_branch
  else
    [ -e "$GITDIR/MERGE_HEAD" ] || { tail_of "$out"; stop "git merge origin/$BASE failed -- the PR is open: $PR_URL"; }
    echo "RESOLVE: merging origin/$BASE into $CUR conflicts -- edit the files below, then run: continue $REPO (or: abort $REPO). The PR is open: $PR_URL"
    show_conflicts
    exit 4
  fi
fi

# 5. squash-merge, back to base
merge_and_return
