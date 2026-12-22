"""Block exact files reported by the user; this is not an antivirus scanner.

Exit 1 on an exact match, 2 on a scan error or unsupported nested archive.
Exit 0 means only that the known hashes weren't found, not that files are safe.
"""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

REPORTED = {
    '9d258b633ce0af6183bb047a22419a36856a6f35ac34de015323f76807570875': 'first reported ZIP',
    '98ef32db346b2817ec316d6b8c0dd422b787e7eb112fc771034e628349dd9aee': 'second reported ZIP',
    '8a506b90ceb1389faeb63ff4f85b06ea6b11888f4b25e38ae76cd91c68de9362': 'HTML reported inside second ZIP',
}
MAX_MEMBER = 128 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_ENTRIES = 10000

class ScanError(Exception):
    pass

def digest_stream(f):
    sha = hashlib.sha256()
    while chunk := f.read(1024 * 1024):
        sha.update(chunk)
    return sha.hexdigest()

def inspect(path: Path, known=REPORTED):
    if not path.is_file():
        raise ScanError(f'Not a regular file: {path}')
    findings = []
    with path.open('rb') as f:
        digest = digest_stream(f)
    if digest in known:
        findings.append((str(path), known[digest]))
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ENTRIES or sum(e.file_size for e in entries) > MAX_TOTAL:
                raise ScanError(f'ZIP exceeds inspection limits: {path}')
            for entry in entries:
                if entry.is_dir():
                    continue
                if entry.flag_bits & 1 or entry.file_size > MAX_MEMBER:
                    raise ScanError(f'Encrypted or oversized ZIP entry: {path}!{entry.filename}')
                with archive.open(entry) as f:
                    header = f.read(4)
                    if header in (b'PK\x03\x04', b'PK\x05\x06', b'PK\x07\x08'):
                        raise ScanError(f'Nested ZIP not inspected: {path}!{entry.filename}')
                    sha = hashlib.sha256(header)
                    while chunk := f.read(1024 * 1024):
                        sha.update(chunk)
                if sha.hexdigest() in known:
                    findings.append((f'{path}!{entry.filename}', known[sha.hexdigest()]))
    return findings

def tracked_files():
    result = subprocess.run(['git', 'ls-files', '-z'], check=True, stdout=subprocess.PIPE)
    return [Path(p.decode('utf-8')) for p in result.stdout.split(b'\0') if p]

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tracked', action='store_true', help='inspect files tracked by Git')
    parser.add_argument('files', nargs='*', type=Path)
    args = parser.parse_args(argv)
    if not args.tracked and not args.files:
        parser.error('provide files or --tracked')
    try:
        paths = (tracked_files() if args.tracked else []) + args.files
        findings = [item for path in paths for item in inspect(path)]
    except (ScanError, OSError, zipfile.BadZipFile, RuntimeError, subprocess.CalledProcessError) as e:
        print(f'Inspection incomplete: {e}', file=sys.stderr)
        return 2
    for filename, reason in findings:
        print(f'BLOCKED: exact match with {reason}: {filename}', file=sys.stderr)
    if findings:
        return 1
    print('No exact match with reported files. This is NOT an antivirus scan and does not establish safety.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
