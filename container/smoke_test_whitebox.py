#!/usr/bin/env python3
"""Smoke test for WhiteboxTools import and backend executable availability."""

import argparse, os

from whitebox import WhiteboxTools


def main_smoke_test_whitebox():
    """Run a minimal WhiteboxTools smoke test."""
    # Instantiate WhiteboxTools (this triggers download_wbt() on first run).
    wbt = WhiteboxTools()
    exe_fp = os.path.join(wbt.exe_path, wbt.exe_name)

    # Confirm the standalone WhiteboxTools executable exists after initialization.
    assert os.path.isfile(exe_fp), f"Expected executable at {exe_fp}"

    # Confirm the executable can be invoked.
    version = wbt.version().strip()
    assert version, "Expected non-empty WhiteboxTools version output."
    print(f"Smoke test passed: {version}")
    print(f"Executable path: {exe_fp}")


def _parse_arguments():
    """Parse command-line arguments and return args/kwargs for main."""
    parser = argparse.ArgumentParser(
        description="Run WhiteboxTools import and instantiation smoke test."
    )
    parser.parse_args()
    return tuple(), {}


if __name__ == "__main__":
    args, kwargs = _parse_arguments()
    main_smoke_test_whitebox(*args, **kwargs)

