"""
snapshot_probe.py — 심종설 컨벤션 호환 wrapper.

`<docx_dir>/scripts/snapshot.py` 가 존재하면 `--check` 모드로 호출하여 결과를 audit_dir 에 캐시.
없으면 SKIP 메시지만 남김.

사용법:
    python snapshot_probe.py <docx_dir> <version_tag> <audit_dir>

여기서 version_tag 는 docx 파일명에서 추출한 "v193" 같은 토큰. 추출 실패 시 인자로 명시.
"""
import sys
import io
import os
import re
import argparse
import subprocess
import datetime


def utf8_stdout():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def main():
    utf8_stdout()
    parser = argparse.ArgumentParser()
    parser.add_argument('docx_dir', help='project root containing scripts/snapshot.py')
    parser.add_argument('version_tag', help='e.g. v193')
    parser.add_argument('audit_dir', help='where to write snapshot_check.txt')
    parser.add_argument('--all', action='store_true', help='use --all instead of --check (milestone mode)')
    args = parser.parse_args()

    snapshot_py = os.path.join(args.docx_dir, 'scripts', 'snapshot.py')
    out_path = os.path.join(args.audit_dir, 'snapshot_check.txt')

    if not os.path.isfile(snapshot_py):
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(f"# snapshot_probe SKIP\n\n")
            f.write(f"Generated: {datetime.datetime.now().isoformat()}\n\n")
            f.write(f"`scripts/snapshot.py` not found at: {snapshot_py}\n\n")
            f.write(f"This is normal for non-심종설 projects. agent2 may proceed without snapshot.py output.\n")
        print(f"SKIP: snapshot.py not found at {snapshot_py}")
        return 0

    flag = '--all' if args.all else '--check'
    cmd = [sys.executable, snapshot_py, args.version_tag, flag]
    print(f"Running: {' '.join(cmd)}")
    try:
        proc = subprocess.run(
            cmd,
            cwd=args.docx_dir,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=300,
        )
    except subprocess.TimeoutExpired:
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write("# snapshot_probe TIMEOUT\n\nsnapshot.py exceeded 300s timeout.\n")
        print("TIMEOUT")
        return 1
    except Exception as e:
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(f"# snapshot_probe ERROR\n\n{type(e).__name__}: {e}\n")
        print(f"ERROR: {e}")
        return 1

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(f"# snapshot_probe result\n\n")
        f.write(f"Generated: {datetime.datetime.now().isoformat()}\n")
        f.write(f"Command: {' '.join(cmd)}\n")
        f.write(f"cwd: {args.docx_dir}\n")
        f.write(f"return code: {proc.returncode}\n\n")
        f.write(f"## stdout\n\n```\n{proc.stdout}\n```\n\n")
        if proc.stderr:
            f.write(f"## stderr\n\n```\n{proc.stderr}\n```\n")

    print(f"wrote {out_path} (rc={proc.returncode})")
    return 0 if proc.returncode == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
