#!/usr/bin/env bash
# Fetch the exact third-party SKILL.md treatments used in the 2026-07-17 run,
# pinned to their upstream commits and verified by SHA-256.
#
# These files are not redistributed in this repository so that third-party
# upstream licenses (notably GPL-3.0 on NeoLabHQ/context-engineering-kit)
# remain cleanly separated from this archive's CC BY 4.0 / MIT dual license.
# See provenance.json for full upstream metadata.

set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fetch_and_verify() {
  local name="$1"
  local url="$2"
  local expected_sha="$3"
  local dest="${DIR}/${name}"

  echo "Fetching ${name}..."
  curl -fsSL "${url}" -o "${dest}"

  local actual_sha
  if command -v sha256sum >/dev/null 2>&1; then
    actual_sha="$(sha256sum "${dest}" | awk '{print $1}')"
  else
    actual_sha="$(shasum -a 256 "${dest}" | awk '{print $1}')"
  fi

  if [[ "${actual_sha}" != "${expected_sha}" ]]; then
    echo "ERROR: SHA-256 mismatch for ${name}" >&2
    echo "  expected: ${expected_sha}" >&2
    echo "  actual:   ${actual_sha}" >&2
    rm -f "${dest}"
    exit 1
  fi
  echo "Verified ${name} (${actual_sha})"
}

# obra/superpowers @ d884ae04edeb (v6.1.1, MIT)
fetch_and_verify \
  "writing-plans.SKILL.md" \
  "https://raw.githubusercontent.com/obra/superpowers/d884ae04edeb/skills/writing-plans/SKILL.md" \
  "272e1af349f5062c28dc282b3e21b220d58d683a7314a10c455b7432ec91d845"

# NeoLabHQ/context-engineering-kit @ a0bfff193862 (v3.1.2, GPL-3.0)
fetch_and_verify \
  "plan-task.SKILL.md" \
  "https://raw.githubusercontent.com/NeoLabHQ/context-engineering-kit/a0bfff193862/plugins/sdd/skills/plan-task/SKILL.md" \
  "0dbb34174f973abfefb9aa0f3a1e59f10e50979a1514a5694526b6494d78668b"

echo "Done. Both third-party treatments are verified in ${DIR}."
