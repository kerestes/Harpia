#!/usr/bin/env bash
set -euo pipefail

# This file is intentionally fetched from an immutable release tag. The release
# API response is the authority for all three downloads below.
api_url="${HARPIA_RELEASE_API_URL:-https://api.github.com/repos/kerestes/Harpia/releases/latest}"
tmp_dir="$(mktemp -d "${TMPDIR:-/tmp}/harpia-install.XXXXXX")"
installer_pid=
active_pid=
cleanup() {
    rm -rf -- "$tmp_dir"
}
trap cleanup EXIT
forward_signal() {
    if [[ -n "$active_pid" ]]; then
        kill "-$1" "$active_pid" 2>/dev/null || true
        wait "$active_pid" 2>/dev/null || true
        active_pid=
    fi
    case "$1" in
        HUP) exit 129 ;;
        INT) exit 130 ;;
        TERM) exit 143 ;;
    esac
}
trap 'forward_signal INT' INT
trap 'forward_signal TERM' TERM
trap 'forward_signal HUP' HUP

for command_name in curl python3 sha256sum; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        printf 'Harpia remote installation requires %s\n' "$command_name" >&2
        exit 1
    fi
done

release_json="$tmp_dir/release.json"
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 \
    "$api_url" --output "$release_json" &
active_pid=$!
wait "$active_pid"
active_pid=

release_values_file="$tmp_dir/release-values"
python3 - "$release_json" >"$release_values_file" 2>"$tmp_dir/parser-error" <<'PY' &
import json
import re
import sys

path = sys.argv[1]
try:
    with open(path, encoding="utf-8") as handle:
        release = json.load(handle)
    tag = release["tag_name"]
    if (
        not isinstance(tag, str)
        or re.fullmatch(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", tag)
        is None
        or release["draft"] is not False
        or release["prerelease"] is not False
    ):
        raise ValueError("invalid tag or release is draft or prerelease")
    assets = release["assets"]
    if not isinstance(assets, list):
        raise ValueError("assets must be a list")
    expected_artifact = f"harpia-framework-{tag}.tar.gz"
    by_name = {}
    for asset in assets:
        if not isinstance(asset, dict):
            raise ValueError("invalid asset")
        name = asset["name"]
        url = asset["browser_download_url"]
        if not isinstance(name, str) or not isinstance(url, str):
            raise ValueError("asset name and URL must be strings")
        if name in by_name:
            raise ValueError("duplicate asset name")
        by_name[name] = url
    if set(by_name) != {expected_artifact, "SHA256SUMS"}:
        raise ValueError("unexpected asset set")
    for name in (expected_artifact, "SHA256SUMS"):
        url = by_name[name]
        if not url.startswith("https://"):
            raise ValueError("asset URL must use HTTPS")
        print(tag)
        print(name)
        print(url)
except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
    print(f"Release metadata is missing, malformed, or not a stable release: {error}", file=sys.stderr)
    raise SystemExit(1)
except Exception as error:
    print(f"Release metadata parser error: {error}", file=sys.stderr)
    raise SystemExit(2)
PY
parser_pid=$!
active_pid=$parser_pid
if wait "$parser_pid"; then
    parser_status=0
else
    parser_status=$?
fi
active_pid=
if [[ "$parser_status" -ne 0 ]]; then
    parser_diagnostic="$(head -c 512 "$tmp_dir/parser-error" 2>/dev/null || true)"
    if [[ -n "$parser_diagnostic" ]]; then
        printf 'Harpia release metadata parser diagnostic: %s\n' "$parser_diagnostic" >&2
    fi
    printf 'Harpia release metadata is invalid; refusing installation\n' >&2
    exit 1
fi
mapfile -t release_values <"$release_values_file"
if [[ "${#release_values[@]}" -ne 6 ]]; then
    printf 'Harpia release metadata parser returned an invalid result\n' >&2
    exit 1
fi

tag="${release_values[0]}"
artifact_name="${release_values[1]}"
artifact_url="${release_values[2]}"
checksums_name="${release_values[4]}"
checksums_url="${release_values[5]}"
artifact="$tmp_dir/$artifact_name"
checksums="$tmp_dir/$checksums_name"
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 \
    "$artifact_url" --output "$artifact" &
active_pid=$!
wait "$active_pid"
active_pid=
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 \
    "$checksums_url" --output "$checksums" &
active_pid=$!
wait "$active_pid"
active_pid=

digest_file="$tmp_dir/expected-digest"
python3 - "$checksums" "$artifact_name" >"$digest_file" 2>"$tmp_dir/checksum-error" <<'PY' &
import re
import sys

lines = [line.strip() for line in open(sys.argv[1], encoding="ascii") if line.strip()]
if len(lines) != 1:
    raise SystemExit("SHA256SUMS must contain exactly one release artifact")
match = re.fullmatch(r"([0-9a-fA-F]{64})[ \t]+(?:\*|)([^\t ]+)", lines[0])
if match is None or match.group(2) != sys.argv[2]:
    raise SystemExit("SHA256SUMS does not bind the release artifact")
print(match.group(1).lower())
PY
checksum_pid=$!
active_pid=$checksum_pid
if wait "$checksum_pid"; then
    checksum_status=0
else
    checksum_status=$?
fi
active_pid=
if [[ "$checksum_status" -ne 0 ]]; then
    checksum_diagnostic="$(head -c 512 "$tmp_dir/checksum-error" 2>/dev/null || true)"
    if [[ -n "$checksum_diagnostic" ]]; then
        printf 'Harpia checksum parser diagnostic: %s\n' "$checksum_diagnostic" >&2
    fi
    exit 1
fi
expected_digest="$(cat "$digest_file")"
actual_digest="$(sha256sum "$artifact" | awk '{print tolower($1)}')"
if [[ "$actual_digest" != "$expected_digest" ]]; then
    printf 'Harpia release checksum verification failed\n' >&2
    exit 1
fi

extract_dir="$tmp_dir/extracted"
mkdir "$extract_dir"
python3 - "$artifact" "$extract_dir" <<'PY' &
import os
import sys
import tarfile

archive_path, destination = sys.argv[1:]
root = os.path.realpath(destination)
with tarfile.open(archive_path, "r:gz") as archive:
    members = archive.getmembers()
    for member in members:
        target = os.path.realpath(os.path.join(destination, member.name))
        if os.path.commonpath((root, target)) != root:
            raise SystemExit("Release archive contains an unsafe path")
        if member.issym() or member.islnk() or not (member.isfile() or member.isdir()):
            raise SystemExit("Release archive contains an unsafe member")
    archive.extractall(destination)
PY
extract_pid=$!
active_pid=$extract_pid
wait "$extract_pid"
active_pid=

mapfile -t roots < <(find "$extract_dir" -mindepth 1 -maxdepth 1 -type d -print)
if [[ "${#roots[@]}" -ne 1 || ! -f "${roots[0]}/install.sh" ]]; then
    printf 'Release archive has an unexpected layout\n' >&2
    exit 1
fi
chmod +x "${roots[0]}/install.sh"
printf 'Installing Harpia %s from a verified release artifact\n' "$tag"
if [[ -t 0 ]]; then
    bash "${roots[0]}/install.sh" --apply <&0 &
    installer_pid=$!
    active_pid=$installer_pid
    if wait "$installer_pid"; then
        status=0
    else
        status=$?
    fi
    installer_pid=
    active_pid=
else
    printf 'No terminal is available; installer prompts will receive EOF\n' >&2
    bash "${roots[0]}/install.sh" --apply </dev/null &
    installer_pid=$!
    active_pid=$installer_pid
    if wait "$installer_pid"; then
        status=0
    else
        status=$?
    fi
    installer_pid=
    active_pid=
fi
exit "$status"
