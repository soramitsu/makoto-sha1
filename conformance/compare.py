"""Check the Makoto SHA-1 import against both versions in Iroha's Cargo.lock."""

import argparse
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent


def run(*command) -> list[bytes]:
    return subprocess.run(command, cwd=HERE, check=True, stdout=subprocess.PIPE).stdout.splitlines()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", type=Path, default=HERE.parents[2] / "target/debug/kamotsu")
    parser.add_argument("--backend", choices=("both", "interpreter", "native"), default="both")
    args = parser.parse_args()
    kamotsu = args.kamotsu.resolve()
    expected = run("cargo", "run", "--locked", "--offline", "--quiet")
    if len(expected) != 11 or any(len(row.split()) != 20 for row in expected):
        raise ValueError("Rust returned an unexpected vector count or digest width")
    if args.backend in ("both", "interpreter"):
        if run(kamotsu, "run") != expected:
            raise ValueError("Interpreter SHA-1 results differ from Rust")
        print("Interpreter matched both Rust versions on 11 digests.", flush=True)
    if args.backend in ("both", "native"):
        run(kamotsu, "build")
        if run(HERE / "target/debug/sha1_vectors") != expected:
            raise ValueError("Checked native SHA-1 results differ from Rust")
        print("Checked native output matched both Rust versions on 11 digests.")


if __name__ == "__main__":
    main()
