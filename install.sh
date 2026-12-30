#!/bin/sh
# Install or update the visuals command in ~/.local/bin.
#
#   ./install.sh                 install wrapper for this checkout
#   ./install.sh --dir DIR       install into DIR instead
#   ./install.sh --uninstall     remove the installed wrapper
#
# Environment:
#   VISUALS_INSTALL_DIR   destination directory (default: ~/.local/bin)
set -eu

usage() {
    sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
}

repo=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
dest_dir=${VISUALS_INSTALL_DIR:-"$HOME/.local/bin"}
uninstall=0

while [ $# -gt 0 ]; do
    case "$1" in
        --dir)
            [ $# -ge 2 ] || { echo "install.sh: --dir needs a path" >&2; exit 2; }
            dest_dir=$2
            shift 2
            ;;
        --dir=*)
            dest_dir=${1#*=}
            shift
            ;;
        --uninstall)
            uninstall=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "install.sh: unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

dest="$dest_dir/visuals"

if [ "$uninstall" = 1 ]; then
    if [ -e "$dest" ] || [ -L "$dest" ]; then
        rm -f -- "$dest"
        echo "visuals: removed $dest"
    else
        echo "visuals: not installed at $dest"
    fi
    exit 0
fi

source_bin="$repo/bin/visuals"
[ -f "$source_bin" ] || { echo "install.sh: missing $source_bin" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "install.sh: python3 is required" >&2; exit 1; }
mkdir -p -- "$dest_dir"

python3 - "$source_bin" "$dest" <<'PY'
import os
import shlex
import sys
from pathlib import Path

source, dest = sys.argv[1], Path(sys.argv[2])
body = f'#!/bin/sh\nexec python3 {shlex.quote(source)} "$@"\n'
if dest.is_file() and not dest.is_symlink() and dest.read_text(encoding="utf-8") == body:
    print(f"visuals: already installed at {dest}")
    raise SystemExit(0)
if dest.exists() or dest.is_symlink():
    if dest.is_dir() and not dest.is_symlink():
        raise SystemExit(f"install.sh: {dest} is a directory")
    backup = dest.with_name(dest.name + ".before-visuals-install")
    if not backup.exists():
        dest.rename(backup)
    else:
        dest.unlink()
tmp = dest.with_name(dest.name + ".new")
tmp.write_text(body, encoding="utf-8")
tmp.chmod(0o755)
os.replace(tmp, dest)
print(f"visuals: installed {dest} -> {source}")
PY

case ":$PATH:" in
    *":$dest_dir:"*) ;;
    *) echo "visuals: note: $dest_dir is not in PATH" ;;
esac
