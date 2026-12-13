#!/usr/bin/env bash
# Prepare the V1 and V2 validation tools in the same isolated job.
set -euo pipefail
: "${RUNNER_TEMP:?set RUNNER_TEMP to an empty cache directory}"
root=$(cd "$(dirname "$0")/.." && pwd)
python -m pip install -r "$root/requirements-validation.txt" playwright==1.62.0 ruff==0.17.7
cd "$RUNNER_TEMP"
fetch() {
  local source="$1" target="$2" sha="$3"
  if [[ ! -e "$target" ]]; then curl --fail --location --retry 3 "$source" -o "$target"; fi
  echo "$sha  $target" | sha256sum --check
}
fetch https://raw.githubusercontent.com/citation-file-format/citation-file-format/1.2.0/schema.json cff.json 0b8d22140da702d766df318dcff3a91af2f39521298dcf36d76315fd99cc169b
fetch https://github.com/leanprover/lean4/releases/download/v4.19.0/lean-4.19.0-linux.tar.zst lean.tar.zst 6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe
fetch https://storage.googleapis.com/chrome-for-testing-public/136.0.7103.25/linux64/chrome-headless-shell-linux64.zip chrome.zip e70d60ab9cacc43a4120b3a5bd08afd764631ecb2ff9d4bb9c62fed0a2c46f4e
tar --zstd -xf lean.tar.zst
unzip -qo chrome.zip
