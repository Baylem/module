#!/usr/bin/env bash
# test-build-sh-name.sh — `build.sh push --name` must fail for an unknown module.
#
# It used to print "skip" and exit 0 having pushed nothing, so a typo looked
# like a successful publish. These tests need no registry and no network: oras
# is a stub that fails loudly if it is ever called.
#
# Run: modules/test-build-sh-name.sh

set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
BUILD="$HERE/build.sh"
pass=0 fail=0

check() { # check <name> <expected> <actual>
  if [[ "$2" == "$3" ]]; then
    echo "ok   - $1"; pass=$((pass + 1))
  else
    echo "FAIL - $1"; echo "       expected: '$2'"; echo "       actual:   '$3'"; fail=$((fail + 1))
  fi
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir "$TMP/bin"
cat > "$TMP/bin/oras" <<STUB
#!/bin/sh
echo "oras must not be called" >&2
touch "$TMP/oras-called"
exit 99
STUB
chmod +x "$TMP/bin/oras"

# build.sh looks for modules next to itself, so a copy gets its own tree.
mkdir "$TMP/repo" "$TMP/repo/no-template" "$TMP/repo/no-meta"
cp "$BUILD" "$TMP/repo/build.sh"
printf 'name: no-template\nversion: 1.0.0\n' > "$TMP/repo/no-template/module.yaml"
: > "$TMP/repo/no-meta/template.yaml"

run() { # run <module name>; sets status and err
  err="$(PATH="$TMP/bin:$PATH" bash "$TMP/repo/build.sh" push --registry localhost:1 --name "$1" 2>&1 >/dev/null)"
  status=$?
}

for name in typo no-template no-meta; do
  run "$name"
  check "--name $name exits 1" "1" "$status"
  check "--name $name is named on stderr" "yes" "$([[ "$err" == *"'$name'"* ]] && echo yes || echo no)"
done
check "oras is never called" "no" "$([[ -e "$TMP/oras-called" ]] && echo yes || echo no)"

echo
echo "passed: $pass  failed: $fail"
[[ $fail -eq 0 ]]
