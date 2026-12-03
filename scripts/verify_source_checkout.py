#!/usr/bin/env python3
"""Fail the preview build if it is not building its declared source commit."""
import argparse
import re
import subprocess


def verify_checkout(expected: str) -> str:
    if not re.fullmatch(r"[0-9a-fA-F]{40}", expected):
        raise ValueError("Expected a full Git commit SHA")
    actual = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD^{commit}"], text=True
    ).strip()
    if actual.lower() != expected.lower():
        raise ValueError(f"Checkout/source mismatch: checked out {actual}, expected {expected}")
    return actual


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit", help="Exact commit whose Windows VST3 is being built")
    args = parser.parse_args()
    try:
        print(verify_checkout(args.commit))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
