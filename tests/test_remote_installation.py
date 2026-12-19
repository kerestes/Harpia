from __future__ import annotations

import hashlib
import io
import json
import os
import pty
import signal
import subprocess
import tarfile
import time
from pathlib import Path

import yaml

import harpia

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "remote-install.sh"


def make_artifact(
    tmp_path: Path, exit_code: int = 0, install_body: str | None = None
) -> tuple[Path, str]:
    source = tmp_path / "source" / "harpia-framework-v0.1.2"
    source.mkdir(parents=True)
    body = install_body or (
        f"#!/bin/sh\nprintf installed > \"$HARPIA_TEST_MARKER\"\nexit {exit_code}\n"
    )
    (source / "install.sh").write_text(body, encoding="utf-8")
    (source / "install.sh").chmod(0o755)
    artifact = tmp_path / "harpia-framework-v0.1.2.tar.gz"
    with tarfile.open(artifact, "w:gz") as archive:
        archive.add(source, arcname=source.name)
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    return artifact, digest


def run_remote(
    tmp_path: Path,
    payload: dict[str, object],
    env: dict[str, str],
    stdin: int | None = None,
    release_json: str | None = None,
) -> subprocess.CompletedProcess[str]:
    if isinstance(payload["assets"], list):
        for asset in payload["assets"]:
            if not asset["browser_download_url"]:
                asset["browser_download_url"] = f"https://fixture/{asset['name']}"
    (tmp_path / "latest").write_text(
        release_json if release_json is not None else json.dumps(payload),
        encoding="utf-8",
    )
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir(exist_ok=True)
    fake_curl = fake_bin / "curl"
    fake_curl.write_text(
        """#!/bin/sh
url=
output=
printf '%s\n' "$*" >> "$HARPIA_CURL_LOG"
while [ "$#" -gt 0 ]; do
    case "$1" in
        --output) output="$2"; shift ;;
        https://fixture/*) url="$1" ;;
    esac
    shift
done
cp "$HARPIA_FAKE_CURL_ROOT/${url#https://fixture/}" "$output"
""",
        encoding="utf-8",
    )
    fake_curl.chmod(0o755)
    process_env = os.environ.copy()
    process_env.update(env)
    process_env["PATH"] = f"{fake_bin}{os.pathsep}{process_env['PATH']}"
    process_env["HARPIA_FAKE_CURL_ROOT"] = str(tmp_path)
    process_env["HARPIA_CURL_LOG"] = str(tmp_path / "curl.log")
    process_env["HARPIA_RELEASE_API_URL"] = "https://fixture/latest"
    return subprocess.run(
        ["bash", str(SCRIPT)],
        text=True,
        capture_output=True,
        env=process_env,
        stdin=subprocess.DEVNULL if stdin is None else stdin,
        check=False,
    )


def release_payload(artifact: Path) -> dict[str, object]:
    return {
        "tag_name": "v0.1.2",
        "draft": False,
        "prerelease": False,
        "assets": [
            {"name": artifact.name, "browser_download_url": ""},
            {"name": "SHA256SUMS", "browser_download_url": ""},
        ],
    }


def test_remote_install_verifies_and_cleans_up(tmp_path: Path) -> None:
    artifact, digest = make_artifact(tmp_path)
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    marker = tmp_path / "marker"
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    result = run_remote(
        tmp_path,
        release_payload(artifact),
        {"HARPIA_TEST_MARKER": str(marker), "TMPDIR": str(temp_root)},
    )
    assert result.returncode == 0, result.stderr
    assert marker.read_text() == "installed"
    assert not list(temp_root.iterdir())


def test_remote_install_checksum_failure_does_not_invoke_installer(
    tmp_path: Path,
) -> None:
    artifact, _digest = make_artifact(tmp_path)
    (tmp_path / "SHA256SUMS").write_text(
        f"{'0' * 64}  {artifact.name}\n", encoding="utf-8"
    )
    marker = tmp_path / "marker"
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    result = run_remote(
        tmp_path,
        release_payload(artifact),
        {"HARPIA_TEST_MARKER": str(marker), "TMPDIR": str(temp_root)},
    )
    assert result.returncode != 0
    assert not marker.exists()
    assert not list(temp_root.iterdir())


def test_remote_install_cleans_up_after_installer_failure(tmp_path: Path) -> None:
    artifact, digest = make_artifact(tmp_path, exit_code=7)
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    result = run_remote(
        tmp_path,
        release_payload(artifact),
        {"TMPDIR": str(temp_root)},
    )
    assert result.returncode == 7
    assert not list(temp_root.iterdir())


def test_remote_install_rejects_http_asset_urls(tmp_path: Path) -> None:
    artifact, digest = make_artifact(tmp_path)
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    payload = release_payload(artifact)
    payload["assets"][0]["browser_download_url"] = "http://fixture/artifact"
    result = run_remote(tmp_path, payload, {})
    assert result.returncode != 0
    assert "metadata" in result.stderr.lower()


def test_remote_install_rejects_duplicate_assets_before_download(
    tmp_path: Path,
) -> None:
    artifact, _digest = make_artifact(tmp_path)
    payload = release_payload(artifact)
    payload["assets"].append(
        {"name": artifact.name, "browser_download_url": "https://fixture/duplicate"}
    )
    result = run_remote(tmp_path, payload, {})
    assert result.returncode != 0
    assert "metadata" in result.stderr.lower()
    assert len((tmp_path / "curl.log").read_text().splitlines()) == 1
    assert not (tmp_path / "marker").exists()


def test_remote_install_rejects_invalid_release_metadata(
    tmp_path: Path,
) -> None:
    artifact, _digest = make_artifact(tmp_path)
    cases = (
        {"tag_name": "v1.2", "draft": False, "prerelease": False},
        {"tag_name": "v0.1.2", "draft": True, "prerelease": False},
        {"tag_name": "v0.1.2", "draft": False, "prerelease": True},
        {"tag_name": "v0.1.2", "draft": False, "prerelease": False, "assets": []},
        {"tag_name": "v0.1.2", "draft": False, "prerelease": False, "assets": "bad"},
        {
            "tag_name": "v0.1.2",
            "draft": False,
            "prerelease": False,
            "assets": [
                {"name": "other.tar.gz", "browser_download_url": ""},
                {"name": "SHA256SUMS", "browser_download_url": ""},
            ],
        },
    )
    for update in cases:
        payload = release_payload(artifact)
        payload.update(update)
        result = run_remote(tmp_path, payload, {})
        assert result.returncode != 0
        assert "metadata" in result.stderr.lower()


def _unsafe_artifact(tmp_path: Path, kind: str) -> Path:
    artifact = tmp_path / "harpia-framework-v0.1.2.tar.gz"
    with tarfile.open(artifact, "w:gz") as archive:
        installer = tarfile.TarInfo("harpia-framework-v0.1.2/install.sh")
        installer.size = 4
        archive.addfile(installer, io.BytesIO(b"test"))
        info = tarfile.TarInfo(
            str(tmp_path / "absolute-escape") if kind == "absolute"
            else "../../outside.txt"
            if kind == "traversal"
            else "harpia-framework-v0.1.2/install.sh"
        )
        if kind in {"symlink", "hardlink"}:
            info.linkname = "target"
            info.type = tarfile.SYMTYPE if kind == "symlink" else tarfile.LNKTYPE
            archive.addfile(info)
        else:
            info.size = 4
            archive.addfile(
                info, None if info.issym() or info.islnk() else io.BytesIO(b"test")
            )
    return artifact


def test_remote_install_rejects_unsafe_archive_members(tmp_path: Path) -> None:
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    for kind in ("traversal", "absolute", "symlink", "hardlink"):
        artifact = _unsafe_artifact(tmp_path, kind)
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        (tmp_path / "SHA256SUMS").write_text(
            f"{digest}  {artifact.name}\n", encoding="utf-8"
        )
        payload = release_payload(artifact)
        marker = tmp_path / "marker"
        result = run_remote(
            tmp_path, payload,
            {"HARPIA_TEST_MARKER": str(marker), "TMPDIR": str(temp_root)},
        )
        assert result.returncode != 0
        assert "unsafe" in result.stderr.lower()
        assert not (tmp_path / "outside.txt").exists()
        assert not (tmp_path / "absolute-escape").exists()
        assert not list(temp_root.iterdir())
        assert not marker.exists()


def test_remote_install_terminal_branch_uses_inherited_terminal(
    tmp_path: Path,
) -> None:
    artifact, digest = make_artifact(
        tmp_path,
        install_body=(
            "#!/bin/sh\n"
            "if [ -t 0 ]; then printf terminal > \"$HARPIA_TEST_MARKER\"; fi\n"
        ),
    )
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    master, slave = pty.openpty()
    try:
        result = run_remote(
            tmp_path,
            release_payload(artifact),
            {"HARPIA_TEST_MARKER": str(tmp_path / "marker")},
            stdin=slave,
        )
    finally:
        os.close(master)
        os.close(slave)
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "marker").read_text() == "terminal"
    assert "no terminal" not in result.stderr.lower()


def test_remote_install_parser_diagnostic_preserves_failure_reason(
    tmp_path: Path,
) -> None:
    result = run_remote(
        tmp_path,
        {
            "tag_name": "v0.1.2",
            "draft": False,
            "prerelease": False,
            "assets": [],
        },
        {},
        release_json="{ malformed",
    )
    assert result.returncode != 0
    assert "parser diagnostic" in result.stderr.lower()
    assert "expecting" in result.stderr.lower()
    assert "refusing installation" in result.stderr.lower()


def test_remote_install_reports_no_terminal_and_passes_eof(tmp_path: Path) -> None:
    artifact, digest = make_artifact(
        tmp_path,
        install_body=(
            "#!/bin/sh\n"
            "if [ -t 0 ]; then exit 9; fi\n"
            "printf no-terminal > \"$HARPIA_TEST_MARKER\"\n"
        ),
    )
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    marker = tmp_path / "marker"
    result = run_remote(
        tmp_path, release_payload(artifact), {"HARPIA_TEST_MARKER": str(marker)}
    )
    assert result.returncode == 0
    assert marker.read_text() == "no-terminal"
    assert "no terminal" in result.stderr.lower()


def test_remote_install_prompt_receives_real_eof_without_installer_invocation(
    tmp_path: Path,
) -> None:
    artifact, digest = make_artifact(
        tmp_path,
        install_body=(
            "#!/bin/sh\n"
            "if read answer; then printf answered > \"$HARPIA_TEST_MARKER\"; "
            "exit 9; fi\n"
            "printf eof > \"$HARPIA_TEST_MARKER\"\n"
        ),
    )
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    marker = tmp_path / "marker"
    result = run_remote(
        tmp_path,
        release_payload(artifact),
        {"HARPIA_TEST_MARKER": str(marker)},
    )
    assert result.returncode == 0
    assert marker.read_text() == "eof"
    assert "no terminal" in result.stderr.lower()


def test_remote_install_rejects_malformed_checksum_manifest_and_cleans_up(
    tmp_path: Path,
) -> None:
    artifact, _digest = make_artifact(tmp_path)
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    for manifest in (
        "",
        "not-a-digest\n",
        f"{'0' * 64}  other.tar.gz\n",
        f"{'0' * 64}  {artifact.name}\n{'1' * 64}  {artifact.name}\n",
    ):
        (tmp_path / "SHA256SUMS").write_text(manifest, encoding="utf-8")
        result = run_remote(
            tmp_path,
            release_payload(artifact),
            {"HARPIA_TEST_MARKER": str(tmp_path / "marker"), "TMPDIR": str(temp_root)},
        )
        assert result.returncode != 0
        assert "sha256sums" in result.stderr.lower()
        assert not (tmp_path / "marker").exists()
        assert not list(temp_root.iterdir())


def test_remote_install_signal_before_installer_aborts_without_invocation(
    tmp_path: Path,
) -> None:
    artifact, digest = make_artifact(tmp_path)
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    env = os.environ.copy()
    env.update(
        {
            "HARPIA_TEST_MARKER": str(tmp_path / "marker"),
            "HARPIA_FAKE_CURL_ROOT": str(tmp_path),
            "HARPIA_RELEASE_API_URL": "https://fixture/latest",
            "TMPDIR": str(temp_root),
        }
    )
    payload = release_payload(artifact)
    for asset in payload["assets"]:
        asset["browser_download_url"] = f"https://fixture/{asset['name']}"
    (tmp_path / "latest").write_text(json.dumps(payload), encoding="utf-8")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_curl = fake_bin / "curl"
    fake_curl.write_text(
        "#!/bin/sh\n"
        "sleep 10 & child=$!\n"
            "trap 'kill \"$child\" 2>/dev/null; wait \"$child\" 2>/dev/null; "
            "exit 143' TERM INT\n"
        "wait \"$child\"\n",
        encoding="utf-8",
    )
    fake_curl.chmod(0o755)
    env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
    process = subprocess.Popen(
        ["bash", str(SCRIPT)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env
    )
    time.sleep(0.1)
    process.send_signal(signal.SIGTERM)
    _stdout, stderr = process.communicate(timeout=5)
    assert process.returncode != 0
    assert not (tmp_path / "marker").exists()
    assert "no terminal" not in stderr.decode().lower()
    assert not list(temp_root.iterdir())


def test_remote_install_forwards_termination_and_cleans_up(tmp_path: Path) -> None:
    artifact, digest = make_artifact(
        tmp_path,
        install_body=(
            "#!/bin/sh\n"
            "printf started > \"$HARPIA_TEST_MARKER\"\n"
            "sleep 30 & child=$!\n"
            "trap 'printf terminated > \"$HARPIA_TEST_TERMINATED\"; "
            "kill \"$child\" 2>/dev/null; wait \"$child\" 2>/dev/null; "
            "exit 143' TERM\n"
            "wait \"$child\"\n"
        ),
    )
    (tmp_path / "SHA256SUMS").write_text(
        f"{digest}  {artifact.name}\n", encoding="utf-8"
    )
    temp_root = tmp_path / "temporary"
    temp_root.mkdir()
    env = os.environ.copy()
    env.update(
        {
            "HARPIA_TEST_MARKER": str(tmp_path / "marker"),
            "HARPIA_TEST_TERMINATED": str(tmp_path / "terminated"),
            "HARPIA_FAKE_CURL_ROOT": str(tmp_path),
            "HARPIA_RELEASE_API_URL": "https://fixture/latest",
            "TMPDIR": str(temp_root),
        }
    )
    payload = release_payload(artifact)
    for asset in payload["assets"]:
        if not asset["browser_download_url"]:
            asset["browser_download_url"] = f"https://fixture/{asset['name']}"
    (tmp_path / "latest").write_text(json.dumps(payload), encoding="utf-8")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_curl = fake_bin / "curl"
    fake_curl.write_text(
        "#!/bin/sh\n"
        "url=; output=\n"
        "while [ \"$#\" -gt 0 ]; do\n"
            "  case \"$1\" in --output) output=\"$2\"; shift;; "
            "https://fixture/*) url=\"$1\";; esac\n"
        "  shift\n"
        "done\n"
        "cp \"$HARPIA_FAKE_CURL_ROOT/${url#https://fixture/}\" \"$output\"\n",
        encoding="utf-8",
    )
    fake_curl.chmod(0o755)
    env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
    process = subprocess.Popen(
        ["bash", str(SCRIPT)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        env=env,
    )
    marker = tmp_path / "marker"
    for _ in range(50):
        if marker.exists():
            break
        time.sleep(0.02)
    assert marker.read_text() == "started"
    process.send_signal(signal.SIGTERM)
    _stdout, stderr = process.communicate(timeout=5)
    assert process.returncode != 0
    assert (tmp_path / "terminated").read_text() == "terminated"
    assert "no terminal" in stderr.lower()
    assert not list(temp_root.iterdir())


def test_release_workflow_is_strict_pinned_and_consistent() -> None:
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    parsed = yaml.safe_load(workflow)
    assert parsed.get("on", parsed.get(True))["push"]["tags"] == ["v*"]
    publish = parsed["jobs"]["publish"]
    checkout = next(
        step
        for step in publish["steps"]
        if step.get("uses", "").startswith("actions/checkout@")
    )
    assert checkout["uses"] == (
        "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
    )
    validation = next(
        step
        for step in publish["steps"]
        if step.get("name") == "Validate stable tag against runtime version"
    )["run"]
    assert "git merge-base --is-ancestor" in validation
    assert r"^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$" in validation
    assert "RELEASE_TAG" in validation
    assert "v$version" in validation
    version = harpia.__version__
    for readme in ("README.md", "README.fr.md", "README.pt-BR.md"):
        text = (ROOT / readme).read_text(encoding="utf-8")
        assert (
            "raw.githubusercontent.com/kerestes/Harpia/"
            f"v{version}/remote-install.sh"
        ) in text
    artifact_step = next(
        step
        for step in publish["steps"]
        if step.get("name") == "Build source artifact and checksum"
    )["run"]
    assert 'artifact="harpia-framework-${RELEASE_TAG}.tar.gz"' in artifact_step
    assert "sha256sum" in artifact_step
