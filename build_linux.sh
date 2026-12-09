#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BUILD_PYTHON="${BUILD_PYTHON:-python3}"

cd "$PROJECT_DIR"

if ! "$BUILD_PYTHON" -m PyInstaller --version >/dev/null 2>&1; then
    printf '%s\n' "PyInstaller is missing. Install build dependencies with:" \
        "  $BUILD_PYTHON -m pip install -r requirements-dev.txt" >&2
    exit 1
fi

"$BUILD_PYTHON" -m PyInstaller \
    --noconfirm \
    --clean \
    --onefile \
    --name chesstics \
    --distpath "$PROJECT_DIR/dist" \
    --workpath "$PROJECT_DIR/build/pyinstaller" \
    --specpath "$PROJECT_DIR/build" \
    "$PROJECT_DIR/main.py"

chmod +x "$PROJECT_DIR/dist/chesstics"

mkdir -p "$PROJECT_DIR/build/release"
cp "$PROJECT_DIR/dist/chesstics" "$PROJECT_DIR/build/release/chesstics"
chmod +x "$PROJECT_DIR/build/release/chesstics"
cat > "$PROJECT_DIR/build/release/RUN-CHESSTICS.txt" <<'EOF'
Chesstics for 64-bit x86 Linux

1. Extract this archive.
2. Open a terminal in the extracted folder.
3. Run: ./chesstics

No separate Python installation is needed. Game saves and stats are stored
in savegame.json and stats.json in the same folder as the binary.
EOF
tar -C "$PROJECT_DIR/build/release" \
    -czf "$PROJECT_DIR/dist/chesstics-linux-x86_64.tar.gz" \
    chesstics RUN-CHESSTICS.txt

printf '\nBuilt Linux executable: %s\n' "$PROJECT_DIR/dist/chesstics"
printf 'Built player archive: %s\n' \
    "$PROJECT_DIR/dist/chesstics-linux-x86_64.tar.gz"
