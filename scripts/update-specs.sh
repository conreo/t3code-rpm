#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
upstream_repo="pingdotgg/t3code"

api_get() {
  local path="$1"
  if command -v gh >/dev/null 2>&1; then
    gh api "$path"
  else
    local auth_args=()
    if [[ -n "${GITHUB_TOKEN:-}" ]]; then
      auth_args=(-H "Authorization: Bearer ${GITHUB_TOKEN}")
    fi
    curl -fsSL -H "Accept: application/vnd.github+json" "${auth_args[@]}" "https://api.github.com/${path}"
  fi
}

releases_json="$(api_get "repos/${upstream_repo}/releases?per_page=30")"

update_spec() {
  local channel="$1"
  local spec_file="$2"
  local asset_prefix="$3"
  local rel_json="$4"

  local tag
  tag="$(jq -er '.tag_name' <<<"$rel_json")"
  local version="${tag#v}"
  local rpm_version="${version/-/\~}"

  local current_version
  current_version="$(awk '/^%global upstream_version / { print $3; exit }' "$spec_file")"

  local x86_asset x86_sha arm_asset arm_sha
  if ! x86_asset="$(jq -er --arg v "T3-Code-${version}-x86_64.AppImage" --arg u "${asset_prefix}-x86_64.AppImage" '
    [.assets[] | select(.name == $v or .name == $u)] | select(length == 1) | .[0] | "\(.name)\t\(.digest // "")"
  ' <<<"$rel_json" 2>/dev/null)" || ! arm_asset="$(jq -er --arg v "T3-Code-${version}-arm64.AppImage" --arg u "${asset_prefix}-arm64.AppImage" '
    [.assets[] | select(.name == $v or .name == $u)] | select(length == 1) | .[0] | "\(.name)\t\(.digest // "")"
  ' <<<"$rel_json" 2>/dev/null)"; then
    echo "[$channel] Release $tag is missing x86_64 or arm64 AppImage asset (likely still uploading); skipping for now."
    return 0
  fi

  local x86_name x86_digest arm_name arm_digest
  IFS=$'\t' read -r x86_name x86_digest <<<"$x86_asset"
  IFS=$'\t' read -r arm_name arm_digest <<<"$arm_asset"
  x86_sha="${x86_digest#sha256:}"
  arm_sha="${arm_digest#sha256:}"

  if [[ ! "$x86_sha" =~ ^[0-9a-f]{64}$ ]] || [[ ! "$arm_sha" =~ ^[0-9a-f]{64}$ ]]; then
    echo "[$channel] Release $tag is missing valid SHA-256 digests (x86_64='$x86_sha', arm64='$arm_sha'); skipping for now."
    return 0
  fi

  local cur_x86_sha cur_arm_sha
  cur_x86_sha="$(awk '/^%global sha256_x86_64 / { print $3; exit }' "$spec_file")"
  cur_arm_sha="$(awk '/^%global sha256_aarch64 / { print $3; exit }' "$spec_file")"

  if [[ "$current_version" == "$version" && "$cur_x86_sha" == "$x86_sha" && "$cur_arm_sha" == "$arm_sha" ]]; then
    echo "[$channel] $spec_file is already up to date ($tag)."
    return 0
  fi

  sed -Ei \
    -e "s/^%global upstream_version .*/%global upstream_version ${version}/" \
    -e "s/^%global asset_x86_64 .*/%global asset_x86_64 ${x86_name}/" \
    -e "s/^%global sha256_x86_64 .*/%global sha256_x86_64 ${x86_sha}/" \
    -e "s/^%global asset_aarch64 .*/%global asset_aarch64 ${arm_name}/" \
    -e "s/^%global sha256_aarch64 .*/%global sha256_aarch64 ${arm_sha}/" \
    -e "s/^(Version:[[:space:]]+).*/\1${rpm_version}/" \
    -e "s/^(Release:[[:space:]]+).*/\11%{?dist}/" \
    "$spec_file"

  if [[ "$current_version" != "$version" ]]; then
    local date_str
    date_str="$(LC_ALL=C date -u '+%a %b %d %Y')"
    local entry="* ${date_str} Automation <actions@github.com> - ${rpm_version}-1\n- Repackage upstream ${tag} (x86_64 + aarch64, SHA-256 verified)\n"
    python3 - "$spec_file" "$entry" <<'PY'
import sys
path, entry = sys.argv[1], sys.argv[2].replace("\\n", "\n")
text = open(path, encoding="utf-8").read()
marker = "%changelog\n"
idx = text.find(marker)
if idx != -1:
    text = text[:idx + len(marker)] + entry + "\n" + text[idx + len(marker):]
    open(path, "w", encoding="utf-8").write(text)
PY
  fi

  if command -v rpmspec >/dev/null 2>&1; then
    rpmspec -P "$spec_file" >/dev/null
  fi
  echo "[$channel] Updated $spec_file to $tag ($rpm_version)."
}

stable_rel="$(api_get "repos/${upstream_repo}/releases/latest" | jq -c 'select(.draft == false and .prerelease == false and (.tag_name | test("^v[0-9]+\\.[0-9]+\\.[0-9]+$")))')"
nightly_rel="$(jq -c '[.[] | select(.draft == false and .prerelease == true and (.tag_name | test("^v[0-9]+\\.[0-9]+\\.[0-9]+-nightly\\.[0-9]{8}\\.[0-9]+$")))] | .[0]' <<<"$releases_json")"

if [[ -n "$stable_rel" && "$stable_rel" != "null" ]]; then
  update_spec "stable" "$repo_root/t3code.spec" "T3-Code" "$stable_rel"
fi

if [[ -n "$nightly_rel" && "$nightly_rel" != "null" ]]; then
  update_spec "nightly" "$repo_root/t3code-nightly.spec" "T3-Code-Nightly" "$nightly_rel"
fi
