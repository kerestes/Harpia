from __future__ import annotations

import hashlib
import io
import logging
import os
import subprocess
import tarfile
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
import yaml

from harpia.install import updater
from harpia.install.updater import UpdateError


def _archive() -> bytes:
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        for name, content in (
            (
                "harpia-framework-v1.2.3/pyproject.toml",
                b"[project]\nname='harpia-framework'\n",
            ),
            ("harpia-framework-v1.2.3/src/harpia/__init__.py", b""),
            ("harpia-framework-v1.2.3/libraries/agents/registry.yml", b""),
            ("harpia-framework-v1.2.3/libraries/skills/registry.yml", b""),
        ):
            info = tarfile.TarInfo(name)
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
    return stream.getvalue()


def test_release_metadata_binds_assets_and_checksum(tmp_path: Path) -> None:
    data = _archive()
    with release_client(data) as client:
        release = updater.resolve_latest_stable_release(tmp_path, client=client)
    assert release.tag == TAG
    assert release.artifact.read_bytes() == data


def test_invalid_release_fails_closed_without_fallback(tmp_path: Path) -> None:
    def respond(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"tag_name": TAG, "draft": True})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        with pytest.raises(UpdateError):
            updater.resolve_latest_stable_release(tmp_path, client=client)


def test_non_ascii_digits_are_not_a_stable_tag(tmp_path: Path) -> None:
    tag = "v١.٢.٣"
    names = [f"harpia-framework-{tag}.tar.gz", "SHA256SUMS"]
    metadata = {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "assets": [
            {
                "name": name,
                "browser_download_url": (
                    f"https://github.com/kerestes/Harpia/releases/download/{tag}/{name}"
                ),
            }
            for name in names
        ],
    }
    calls: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return httpx.Response(200, json=metadata)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(UpdateError):
            updater.resolve_latest_stable_release(tmp_path, client=client)
    assert calls == [updater._RELEASE_API_URL]


def test_stable_archive_does_not_require_git(tmp_path: Path) -> None:
    root = tmp_path / "harpia-framework-v1.2.3"
    (root / "src" / "harpia").mkdir(parents=True)
    (root / "libraries" / "agents").mkdir(parents=True)
    (root / "libraries" / "skills").mkdir(parents=True)
    (root / "pyproject.toml").write_text("[project]\nname='harpia-framework'\n")
    (root / "src" / "harpia" / "__init__.py").write_text("")
    (root / "libraries" / "agents" / "registry.yml").write_text("")
    (root / "libraries" / "skills" / "registry.yml").write_text("")
    assert updater.Updater._validate_source(root, require_git=False) == root


def test_gitless_stable_archive_reaches_candidate_promotion(tmp_path: Path) -> None:
    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )

    managed = make_active_installation(tmp_path)
    with release_client(_archive()) as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=FakeVenvBuilder(), release_client=client
        )
        result = instance.update_stable(managed)
    assert result.release_tag == TAG
    assert (managed / ".venv" / "bin" / "python").read_text() == "python"
    assert (managed / "config.yml").read_text() == "keep: true\n"


def test_stable_builder_failure_cleans_candidate_and_preserves_active(
    tmp_path: Path,
) -> None:
    from test_install_update import FakeRunner, make_active_installation

    class BrokenBuilder:
        def create(self, path: Path) -> None:
            path.mkdir()
            raise RuntimeError("base Python unavailable")

    managed = make_active_installation(tmp_path)
    with release_client(_archive()) as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=BrokenBuilder(), release_client=client
        )
        with pytest.raises(UpdateError, match="base Python unavailable"):
            instance.update_stable(managed)
    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))
    assert (managed / "config.yml").read_text() == "keep: true\n"


def test_dev_validation_is_exact_root_and_does_not_need_release_lookup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    monkeypatch.chdir(checkout)
    monkeypatch.setattr(updater, "git_output", lambda *args: str(checkout))
    monkeypatch.setattr(
        updater.Updater,
        "_validate_source",
        lambda path, **kwargs: checkout,
    )
    monkeypatch.setattr(
        updater,
        "resolve_local_instance",
        lambda path: SimpleNamespace(directory=checkout),
    )
    monkeypatch.setattr(
        updater,
        "resolve_latest_stable_release",
        lambda: pytest.fail("stable release lookup must not run in --dev mode"),
    )
    assert updater._validate_dev_checkout() == checkout


TAG = "v1.2.3"
NAME = f"harpia-framework-{TAG}.tar.gz"
BASE = f"https://github.com/kerestes/Harpia/releases/download/{TAG}/"


def archive(entries: list[tuple[str, bytes]]) -> bytes:
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as tar:
        for name, body in entries:
            member = tarfile.TarInfo(name)
            member.size = len(body)
            tar.addfile(member, io.BytesIO(body))
    return data.getvalue()


def release_client(
    data: bytes, *, checksum: bytes | None = None, requests: list[str] | None = None
) -> httpx.Client:
    metadata = {
        "tag_name": TAG,
        "draft": False,
        "prerelease": False,
        "assets": [
            {"name": name, "browser_download_url": BASE + name}
            for name in (NAME, "SHA256SUMS")
        ],
    }

    def handle(request: httpx.Request) -> httpx.Response:
        if requests is not None:
            requests.append(str(request.url))
        if str(request.url) == updater._RELEASE_API_URL:
            return httpx.Response(200, json=metadata)
        if str(request.url) == BASE + NAME:
            return httpx.Response(200, content=data)
        if str(request.url) == BASE + "SHA256SUMS":
            content = (
                checksum or f"{hashlib.sha256(data).hexdigest()}  {NAME}\n".encode()
            )
            return httpx.Response(200, content=content)
        return httpx.Response(404)

    return httpx.Client(transport=httpx.MockTransport(handle))


def test_rejects_non_ascii_checksum_before_candidate(tmp_path: Path) -> None:
    with release_client(b"archive", checksum=b"\xff") as client:
        with pytest.raises(UpdateError):
            updater.resolve_latest_stable_release(tmp_path, client=client)


def test_rejects_unsafe_archive_before_writing(tmp_path: Path) -> None:
    source = tmp_path / "release.tar.gz"
    source.write_bytes(archive([(f"harpia-framework-{TAG}/../escape", b"bad")]))
    destination = tmp_path / "extract"
    destination.mkdir()
    with pytest.raises(UpdateError):
        updater._extract_release(source, destination, TAG)
    assert list(destination.iterdir()) == []


def test_corrupt_deflate_stream_is_reported_as_update_error(tmp_path: Path) -> None:
    source = tmp_path / "corrupt"
    source.write_bytes(b"\x1f\x8b\x08\x00" + b"\x00" * 6 + b"\x06")
    destination = tmp_path / "extract"
    destination.mkdir()
    with pytest.raises(UpdateError):
        updater._extract_release(source, destination, TAG)


def test_stable_main_never_falls_back_to_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class DevOnly:
        def update(self, **kwargs: object) -> None:
            pytest.fail("stable update must not fall back to checkout")

    monkeypatch.setattr(updater, "build_production_updater", lambda: DevOnly())
    assert updater.main(managed_root=tmp_path) == 1


@pytest.mark.parametrize(
    "url",
    [
        "https://evil.example/kerestes/Harpia/releases/download/v1.2.3/SHA256SUMS",
        "https://github.com.evil.example/kerestes/Harpia/releases/download/v1.2.3/SHA256SUMS",
        "https://user@github.com/kerestes/Harpia/releases/download/v1.2.3/SHA256SUMS",
        BASE + "SHA256SUMS?x=1",
        BASE + "SHA256SUMS#fragment",
        "https://github.com:444/kerestes/Harpia/releases/download/v1.2.3/SHA256SUMS",
    ],
)
def test_untrusted_initial_asset_url_is_rejected(tmp_path: Path, url: str) -> None:
    requests: list[str] = []
    metadata = {
        "tag_name": TAG,
        "draft": False,
        "prerelease": False,
        "assets": [
            {"name": NAME, "browser_download_url": BASE + NAME},
            {"name": "SHA256SUMS", "browser_download_url": url},
        ],
    }

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(str(request.url))
        return httpx.Response(200, json=metadata)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(UpdateError):
            updater.resolve_latest_stable_release(tmp_path, client=client)
    assert requests == [updater._RELEASE_API_URL]


@pytest.mark.parametrize(
    "target",
    ["http://github.com/x", "https://evil.example/x", "https://codeload.github.com/x"],
)
def test_redirect_target_rejected_before_request(tmp_path: Path, target: str) -> None:
    requests: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(str(request.url))
        return httpx.Response(302, headers={"location": target})

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(UpdateError):
            updater._download(client, BASE + NAME, tmp_path / "asset", 100)
    assert requests == [BASE + NAME]


def test_redirect_allowlisted_and_loop_rejected(tmp_path: Path) -> None:
    requests: list[str] = []
    target = "https://release-assets.githubusercontent.com/object?signature=secret"

    def handle(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        requests.append(url)
        if url == BASE + NAME:
            return httpx.Response(302, headers={"location": target})
        return httpx.Response(200, content=b"ok")

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        updater._download(client, BASE + NAME, tmp_path / "asset", 100)
    assert requests == [BASE + NAME, target]
    assert (tmp_path / "asset").read_bytes() == b"ok"

    with httpx.Client(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(302, headers={"location": BASE + NAME})
        )
    ) as client:
        with pytest.raises(UpdateError, match="loop"):
            updater._download(client, BASE + NAME, tmp_path / "loop", 100)


def test_signed_redirect_is_not_logged(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    target = "https://release-assets.githubusercontent.com/object?signature=top-secret"

    def handle(request: httpx.Request) -> httpx.Response:
        if str(request.url) == BASE + NAME:
            return httpx.Response(302, headers={"location": target})
        return httpx.Response(200, content=b"ok")

    caplog.set_level(logging.INFO, logger="httpx")
    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        updater._download(client, BASE + NAME, tmp_path / "asset", 100)
    assert "top-secret" not in caplog.text


def test_redirect_limit_stops_before_unbounded_requests(tmp_path: Path) -> None:
    requests: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(str(request.url))
        return httpx.Response(302, headers={"location": f"/redirect-{len(requests)}"})

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(UpdateError, match="redirect limit"):
            updater._download(client, BASE + NAME, tmp_path / "asset", 100)
    assert len(requests) == updater._MAX_REDIRECTS + 1


@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_actual_download_size_boundary(tmp_path: Path, delta: int) -> None:
    data = b"x" * (updater._MAX_ARTIFACT + delta)
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(
                200, headers={"content-length": "1"}, content=data
            )
        )
    ) as client:
        if delta > 0:
            with pytest.raises(UpdateError, match="size limit"):
                updater._download(
                    client, BASE + NAME, tmp_path / "asset", updater._MAX_ARTIFACT
                )
        else:
            updater._download(
                client, BASE + NAME, tmp_path / "asset", updater._MAX_ARTIFACT
            )
            assert (tmp_path / "asset").stat().st_size == len(data)


@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_extracted_regular_file_size_boundary(tmp_path: Path, delta: int) -> None:
    data = b"x" * (updater._MAX_EXTRACTED + delta)
    source = tmp_path / "archive"
    source.write_bytes(archive([(f"harpia-framework-{TAG}/file", data)]))
    destination = tmp_path / "extract"
    destination.mkdir()
    if delta > 0:
        with pytest.raises(UpdateError, match="size limit"):
            updater._extract_release(source, destination, TAG)
        assert list(destination.iterdir()) == []
    else:
        root = updater._extract_release(source, destination, TAG)
        assert (root / "file").stat().st_size == len(data)


def test_actual_extracted_bytes_are_bounded_independently_of_headers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "archive"
    source.write_bytes(archive([(f"harpia-framework-{TAG}/file", b"ok")]))
    destination = tmp_path / "extract"
    destination.mkdir()
    monkeypatch.setattr(updater, "_MAX_EXTRACTED", 3)
    monkeypatch.setattr(
        tarfile.TarFile, "extractfile", lambda *args: io.BytesIO(b"four")
    )
    with pytest.raises(UpdateError, match="size limit"):
        updater._extract_release(source, destination, TAG)


@pytest.mark.parametrize(
    "checksum",
    [
        b"invalid\n",
        b"0" * 64 + b"  wrong\n",
        b"0" * 64 + b"  harpia-framework-v1.2.3.tar.gz\n",
        b"0" * 64 + b"  harpia-framework-v1.2.3.tar.gz\nextra\n",
        b"\xff",
    ],
)
def test_invalid_checksum_cannot_create_candidate(
    tmp_path: Path, checksum: bytes
) -> None:
    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )

    managed = make_active_installation(tmp_path)
    builder = FakeVenvBuilder()
    with release_client(_archive(), checksum=checksum) as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=builder, release_client=client
        )
        with pytest.raises(UpdateError):
            instance.update_stable(managed)
    assert builder.paths == []
    assert (managed / ".venv/bin/python").read_text() == "old"


@pytest.mark.parametrize(
    "kind", ["symlink", "hardlink", "fifo", "duplicate", "collision"]
)
def test_unsafe_archive_members_are_rejected_before_writes(
    tmp_path: Path, kind: str
) -> None:
    data = io.BytesIO()
    root = f"harpia-framework-{TAG}"
    with tarfile.open(fileobj=data, mode="w:gz") as tar:
        member = tarfile.TarInfo(f"{root}/item")
        if kind == "symlink":
            member.type = tarfile.SYMTYPE
            member.linkname = "target"
        elif kind == "hardlink":
            member.type = tarfile.LNKTYPE
            member.linkname = f"{root}/target"
        elif kind == "fifo":
            member.type = tarfile.FIFOTYPE
        tar.addfile(member)
        if kind == "duplicate":
            tar.addfile(tarfile.TarInfo(f"{root}/./item"))
        if kind == "collision":
            tar.addfile(tarfile.TarInfo(f"{root}/item/child"))
    source = tmp_path / "archive"
    source.write_bytes(data.getvalue())
    destination = tmp_path / "extract"
    destination.mkdir()
    with pytest.raises(UpdateError):
        updater._extract_release(source, destination, TAG)
    assert list(destination.iterdir()) == []


def test_stable_main_reports_tag_without_developer_hint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )

    managed = make_active_installation(tmp_path)
    with release_client(_archive()) as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=FakeVenvBuilder(), release_client=client
        )
        monkeypatch.setattr(
            updater, "build_production_updater", lambda instance=instance: instance
        )
        assert updater.main(managed_root=managed) == 0
    output = capsys.readouterr().out
    assert TAG in output
    assert "harpia dev setup" not in output


def test_stable_terminal_reports_download_and_promotion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sys

    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )

    class Terminal(io.StringIO):
        def isatty(self) -> bool:
            return True

    output = Terminal()
    monkeypatch.setattr(sys, "stdout", output)
    with release_client(_archive()) as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=FakeVenvBuilder(), release_client=client
        )
        monkeypatch.setattr(updater, "build_production_updater", lambda: instance)
        assert updater.main(managed_root=make_active_installation(tmp_path)) == 0
    assert "Resolving and downloading stable release" in output.getvalue()
    assert "Promoting the verified candidate virtual environment" in output.getvalue()


def test_binary_checksum_form_is_accepted(tmp_path: Path) -> None:
    data = _archive()
    checksum = f"{hashlib.sha256(data).hexdigest()} *{NAME}\n".encode()
    with release_client(data, checksum=checksum) as client:
        assert updater.resolve_latest_stable_release(tmp_path, client=client).tag == TAG


def test_cli_stable_resolves_once_and_promotes_gitless_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )
    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / "data"))
    monkeypatch.chdir(home)
    managed = make_active_installation(tmp_path)
    monkeypatch.setattr(updater, "managed_installation_path", lambda: managed)
    requests: list[str] = []
    with release_client(_archive(), requests=requests) as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=FakeVenvBuilder(), release_client=client
        )
        monkeypatch.setattr(updater, "build_production_updater", lambda: instance)
        result = CliRunner().invoke(app, ["update"])
    assert result.exit_code == 0, result.output
    assert TAG in result.stdout
    assert "harpia dev setup" not in result.stdout
    assert requests == [updater._RELEASE_API_URL, BASE + "SHA256SUMS", BASE + NAME]
    assert (managed / ".venv/bin/python").read_text() == "python"
    assert (managed / "config.yml").read_text() == "keep: true\n"


def test_non_ascii_checksum_cli_error_is_bounded_and_preserves_installation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import tempfile

    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )
    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / "data"))
    temporary = tmp_path / "temporary"
    temporary.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(temporary))
    managed = make_active_installation(tmp_path)
    monkeypatch.setattr(updater, "managed_installation_path", lambda: managed)
    builder = FakeVenvBuilder()
    with release_client(_archive(), checksum=b"\xff") as client:
        instance = updater.Updater(
            runner=FakeRunner(), venv_builder=builder, release_client=client
        )
        monkeypatch.setattr(updater, "build_production_updater", lambda: instance)
        result = CliRunner().invoke(app, ["update"])
    assert result.exit_code == 1
    assert "checksum metadata is invalid" in result.stderr
    assert "Traceback" not in result.stderr
    assert builder.paths == []
    assert (managed / ".venv/bin/python").read_text() == "old"
    assert (managed / "config.yml").read_text() == "keep: true\n"
    assert list(temporary.iterdir()) == []


def test_real_dev_git_root_and_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from test_install_update import (
        make_active_installation,
        make_checkout,
        make_updater,
    )

    from harpia.config.project_config import (
        LibraryVersions,
        ProjectConfig,
        ProjectInfo,
        StackSelection,
        create_project_identity,
    )

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / "data"))
    checkout = make_checkout(tmp_path)
    (checkout / ".git").rmdir()
    env = os.environ.copy()
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def git(*args: str) -> None:
        subprocess.run(
            ["git", "-C", str(checkout), *args],
            check=True,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    git("init")
    git(
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.test",
        "commit",
        "--allow-empty",
        "-m",
        "synthetic",
    )
    worktree = tmp_path / "worktree"
    git("worktree", "add", "-b", "synthetic-worktree", str(worktree))
    config = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("synthetic"),
        project=ProjectInfo(name="synthetic"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
    )
    managed = make_active_installation(tmp_path)
    for root in (checkout, worktree):
        if root == worktree:
            for name in ("src", "libraries", "pyproject.toml"):
                import shutil

                source = checkout / name
                if source.is_dir():
                    shutil.copytree(source, root / name)
                else:
                    shutil.copyfile(source, root / name)
        metadata = root / ".harpia"
        metadata.mkdir()
        (metadata / "project.yml").write_text(
            yaml.safe_dump(config.model_dump(mode="json")), encoding="utf-8"
        )
        (root / "modified.txt").write_text("local changes")
        monkeypatch.chdir(root)
        instance, _ = make_updater()
        monkeypatch.setattr(
            updater, "build_production_updater", lambda instance=instance: instance
        )
        monkeypatch.setattr(
            updater,
            "resolve_latest_stable_release",
            lambda *args, **kwargs: pytest.fail("dev must not resolve a release"),
        )
        assert updater.main(managed_root=managed, dev=True) == 0
        assert "harpia dev setup" in capsys.readouterr().out
        nested = root / "nested"
        nested.mkdir()
        monkeypatch.chdir(nested)
        assert updater.main(managed_root=managed, dev=True) == 1
        monkeypatch.chdir(root)
        project_file = metadata / "project.yml"
        original = project_file.read_bytes()
        project_file.write_text("invalid: [")
        assert updater.main(managed_root=managed, dev=True) == 1
        project_file.unlink()
        assert updater.main(managed_root=managed, dev=True) == 1
        parent_metadata = tmp_path / ".harpia"
        parent_metadata.mkdir()
        (parent_metadata / "project.yml").write_bytes(original)
        assert updater.main(managed_root=managed, dev=True) == 1
        (parent_metadata / "project.yml").unlink()
        parent_metadata.rmdir()
        project_file.write_bytes(original)
        pyproject = root / "pyproject.toml"
        original_project = pyproject.read_bytes()
        pyproject.write_text("[project]\nname='other-project'\n")
        assert updater.main(managed_root=managed, dev=True) == 1
        pyproject.write_bytes(original_project)


@pytest.mark.parametrize("fail_on", ["check", "Final"])
def test_stable_failure_preserves_environment_and_cleans_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fail_on: str
) -> None:
    import tempfile

    from test_install_update import (
        FakeRunner,
        FakeVenvBuilder,
        make_active_installation,
    )

    managed = make_active_installation(tmp_path)
    temporary = tmp_path / "temporary"
    temporary.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(temporary))
    runner = FakeRunner(fail_on="check" if fail_on == "check" else None)
    instance_builder = FakeVenvBuilder()
    with release_client(_archive()) as client:
        instance = updater.Updater(
            runner=runner, venv_builder=instance_builder, release_client=client
        )
        if fail_on == "Final":
            real_verify = instance._verify_environment

            def verify(interpreter: Path, *, stage: str) -> None:
                if stage == "Final":
                    raise UpdateError("synthetic final failure")
                real_verify(interpreter, stage=stage)

            monkeypatch.setattr(instance, "_verify_environment", verify)
        with pytest.raises(UpdateError):
            instance.update_stable(managed)
    assert (managed / ".venv/bin/python").read_text() == "old"
    assert (managed / "config.yml").read_text() == "keep: true\n"
    assert list(temporary.iterdir()) == []
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))
