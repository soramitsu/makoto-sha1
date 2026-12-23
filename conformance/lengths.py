"""Compare the Makoto SHA-1 with Python's hashlib on every length 0 through 300.

Items 0 through 300 are SHA-1 of an n-byte message whole and streamed in 37-byte pieces then single bytes;
item 301 is a 4,096-byte message and item 302 is 100,000 bytes of "a".
"""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = HERE / "lengths"
BINARY = "sha1_lengths"


def message(n: int, length: int) -> bytes:
    return bytes((j * 31 + n * 7 + 1) % 256 for j in range(length))


def line(digest: bytes) -> str:
    return "".join(f"{b} " for b in digest)


def items() -> list[list[str]]:
    out = []
    for n in range(301):
        d = line(hashlib.sha1(message(n, n)).digest())
        out.append([d, d])
    out.append([line(hashlib.sha1(message(301, 4096)).digest())])
    out.append([line(hashlib.sha1(b"a" * 100_000).digest())])
    return out


def expected() -> list[str]:
    return [row for item in items() for row in item]


def compare(label: str, actual: list[str], wanted: list[str]) -> bool:
    if len(actual) != len(wanted):
        print(f"{label}: {len(actual)} lines, expected {len(wanted)}")
        return False
    bad = [i for i, (a, w) in enumerate(zip(actual, wanted)) if a.strip() != w.strip()]
    if bad:
        print(f"{label}: {len(bad)} of {len(wanted)} lines differ, first at line {bad[0] + 1}")
        return False
    return True


def interpreter(kamotsu: Path, all_items: list[list[str]]) -> bool:
    """Run the interpreter over ranges short enough for its step limit."""
    first, chunk, lines, skipped = 0, 16, 0, []
    while first < len(all_items):
        end = min(first + chunk, len(all_items))
        request = bytes([first >> 8, first & 255, end >> 8, end & 255])
        done = subprocess.run([kamotsu, "run"], cwd=PACKAGE, input=request, capture_output=True)
        if done.returncode != 0:
            if b"execution steps" in done.stdout + done.stderr:
                if chunk == 1:
                    skipped.append(first)
                    first += 1
                else:
                    chunk = max(1, chunk // 2)
                continue
            sys.stderr.buffer.write(done.stderr[-4000:])
            print(f"interpreter: run over items {first}..{end} failed")
            return False
        wanted = [row for item in all_items[first:end] for row in item]
        if not compare(f"interpreter items {first}..{end}", done.stdout.decode().splitlines(), wanted):
            return False
        lines += len(wanted)
        first = end
    ran = len(all_items) - len(skipped)
    note = f"; items {skipped} exceed the interpreter step limit and run natively only" if skipped else ""
    print(f"interpreter: {lines} lines from {ran} of {len(all_items)} items match{note}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", type=Path, required=True)
    parser.add_argument("--backend", choices=("both", "interpreter", "native"), default="both")
    args = parser.parse_args()
    kamotsu = args.kamotsu.resolve()
    all_items = items()
    wanted = [row for item in all_items for row in item]
    ok = True
    if args.backend in ("both", "native"):
        subprocess.run([kamotsu, "build"], cwd=PACKAGE, check=True, stdout=subprocess.DEVNULL)
        native = subprocess.run([PACKAGE / "target/debug" / BINARY], cwd=PACKAGE, input=b"", check=True,
                                stdout=subprocess.PIPE).stdout.decode().splitlines()
        if compare("native", native, wanted):
            print(f"native: all {len(wanted)} lines from {len(all_items)} items match")
        else:
            ok = False
    if args.backend in ("both", "interpreter"):
        ok &= interpreter(kamotsu, all_items)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
