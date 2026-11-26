#!/usr/bin/env bash
# Fails if a tracked file holds something that must not be published:
# a home directory path, an email address, or a private pattern.
#
# Private patterns (one extended regex per line, matched case-insensitively)
# come from two places, so that the list itself is never published:
#   - the LEAK_PATTERNS environment variable (a repository secret in CI)
#   - ~/.config/johanviberg-plugins/leak-patterns on your own machine
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

patterns=$(mktemp)
trap 'rm -f "$patterns"' EXIT
{
  echo '/Users/[A-Za-z0-9._-]+'
  echo '/home/[A-Za-z0-9._-]+/'
  echo '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}'
  printf '%s\n' "${LEAK_PATTERNS:-}"
  local_file="$HOME/.config/johanviberg-plugins/leak-patterns"
  if [ -f "$local_file" ]; then cat "$local_file"; fi
} | grep -v '^[[:space:]]*$' | grep -v '^#' > "$patterns"

if git ls-files -z | grep -zv '^scripts/check-leaks.sh$' \
  | xargs -0 grep -nIiE -f "$patterns" --; then
  echo "check-leaks: the lines above must not be published." >&2
  exit 1
fi
echo "check-leaks: nothing found."
