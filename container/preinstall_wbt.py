#!/usr/bin/env python3
"""Preinstall WhiteboxTools executable into the installed whitebox package."""

import argparse, importlib.util, os, shutil, stat, tempfile, urllib.request, zipfile
from pathlib import Path

ARCHIVE_NAME = "WhiteboxTools_linux_amd64.zip"
FALLBACK_WHITEBOXGEO_URL = f"https://www.whiteboxgeo.com/WBT_Linux/{ARCHIVE_NAME}"
GITHUB_RELEASE_URL_TEMPLATE = (
    "https://github.com/cefect/whitebox-python/releases/download/{wbt_tag}/" + ARCHIVE_NAME
)


def main_preinstall_wbt(archive_source_l):
    """Download WhiteboxTools and normalize expected package paths."""
    # Validate major inputs before any network or filesystem work.
    assert archive_source_l, "archive_source_l must contain at least one source."
    assert all(isinstance(source, str) and source for source in archive_source_l), (
        "All archive sources must be non-empty strings."
    )

    # Resolve the installed whitebox package location.
    whitebox_spec = importlib.util.find_spec("whitebox")
    assert whitebox_spec is not None and whitebox_spec.origin is not None, "whitebox package is not installed."
    pkg_dir = Path(whitebox_spec.origin).resolve().parent
    exe_dir = pkg_dir / "WBT"
    exe_dir.mkdir(parents=True, exist_ok=True)

    # Download and extract the WhiteboxTools archive.
    with tempfile.TemporaryDirectory(prefix="wbt-preinstall-") as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        archive_fp = tmp_dir / "whitebox_tools_download.zip"
        extract_dir = tmp_dir / "extract"
        extract_dir.mkdir(parents=True, exist_ok=True)

        last_error = None
        for idx, archive_source in enumerate(archive_source_l):
            local_archive_fp = Path(archive_source)
            if local_archive_fp.is_file():
                print(f"Using local WhiteboxTools archive from {local_archive_fp.resolve()}")
                shutil.copy2(local_archive_fp, archive_fp)
                last_error = None
                break
            if archive_source == FALLBACK_WHITEBOXGEO_URL and idx > 0:
                print(
                    f"[WARNING] Falling back to upstream WhiteboxGeo archive after prior attempts failed: "
                    f"{archive_source}"
                )
            try:
                print(f"Downloading WhiteboxTools archive from {archive_source}")
                with urllib.request.urlopen(archive_source, timeout=500) as response, open(
                    archive_fp, "wb"
                ) as file_obj:
                    file_obj.write(response.read())
                last_error = None
                break
            except Exception as exc:
                print(f"Download failed for {archive_source}: {exc}")
                last_error = exc
        if last_error is not None:
            raise last_error

        print(f"Extracting archive to {extract_dir}")
        with zipfile.ZipFile(archive_fp, "r") as zip_ref:
            zip_ref.extractall(extract_dir)

        # Prefer the executable whose sibling directories include img/plugins.
        exe_candidates = sorted(path for path in extract_dir.rglob("whitebox_tools") if path.is_file())
        assert exe_candidates, f"Could not find whitebox_tools in extracted archive at {extract_dir}"
        exe_src, img_src, plugins_src = None, None, None
        for candidate in exe_candidates:
            if (candidate.parent / "img").is_dir() and (candidate.parent / "plugins").is_dir():
                exe_src = candidate
                img_src = candidate.parent / "img"
                plugins_src = candidate.parent / "plugins"
                break

        # Fallback to broad directory search if sibling layout differs.
        if exe_src is None:
            exe_src = exe_candidates[0]
            img_candidates = sorted(path for path in extract_dir.rglob("img") if path.is_dir())
            plugin_candidates = sorted(path for path in extract_dir.rglob("plugins") if path.is_dir())
            assert img_candidates, f"Could not find img directory in extracted archive at {extract_dir}"
            assert plugin_candidates, f"Could not find plugins directory in extracted archive at {extract_dir}"
            img_src = img_candidates[0]
            plugins_src = plugin_candidates[0]

        # Copy executable and resource folders to the expected WBT path.
        exe_dst = exe_dir / "whitebox_tools"
        shutil.copy2(exe_src, exe_dst)
        exe_dst.chmod(exe_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        if (exe_dir / "img").exists():
            shutil.rmtree(exe_dir / "img")
        if (exe_dir / "plugins").exists():
            shutil.rmtree(exe_dir / "plugins")
        shutil.copytree(img_src, exe_dir / "img")
        shutil.copytree(plugins_src, exe_dir / "plugins")

    # Mirror executable/resources to package root for whitebox runtime lookups.
    if (pkg_dir / "img").exists():
        shutil.rmtree(pkg_dir / "img")
    if (pkg_dir / "plugins").exists():
        shutil.rmtree(pkg_dir / "plugins")
    if (pkg_dir / "whitebox_tools").exists():
        (pkg_dir / "whitebox_tools").unlink()
    shutil.copy2(exe_dir / "whitebox_tools", pkg_dir / "whitebox_tools")
    shutil.copytree(exe_dir / "img", pkg_dir / "img")
    shutil.copytree(exe_dir / "plugins", pkg_dir / "plugins")

    # Ensure executables have execute bits for container runtime.
    (pkg_dir / "whitebox_tools").chmod(
        (pkg_dir / "whitebox_tools").stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
    )
    for plugin_fp in (pkg_dir / "plugins").iterdir():
        if plugin_fp.is_file() and plugin_fp.suffix != ".json":
            plugin_fp.chmod(plugin_fp.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    print("Preinstall complete.")
    print(f"    package: {pkg_dir}")
    print(f"    executable: {pkg_dir / 'whitebox_tools'}")
    print(f"    resources: {pkg_dir / 'img'}")
    print(f"    plugins: {pkg_dir / 'plugins'}")


def _parse_arguments():
    """Parse command-line arguments and return args/kwargs for main."""
    parser = argparse.ArgumentParser(description="Preinstall WhiteboxTools executable assets.")
    parser.add_argument(
        "--url",
        action="append",
        default=[],
        help="Archive URL to try. Repeat to provide fallback URLs.",
    )
    parser.add_argument(
        "--wbt-tag",
        default=os.environ.get("wbt_tag", "v2.4.0_container"),
        help="GitHub release tag to use for the cefect whitebox-python archive.",
    )
    parsed = parser.parse_args()
    if parsed.url:
        archive_source_l = parsed.url
    else:
        archive_source_l = [
            str(Path("container") / ARCHIVE_NAME),
            str(Path(__file__).resolve().parent / ARCHIVE_NAME),
            GITHUB_RELEASE_URL_TEMPLATE.format(wbt_tag=parsed.wbt_tag),
            FALLBACK_WHITEBOXGEO_URL,
        ]
    return (archive_source_l,), {}


if __name__ == "__main__":
    args, kwargs = _parse_arguments()
    main_preinstall_wbt(*args, **kwargs)
