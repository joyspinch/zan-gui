#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ZANC="${ZANC:-/Users/qq/Desktop/zan-lang/build/zanc}"
BUILD_DIR="$ROOT/build"

if [[ -d "/Users/qq/.homebrew/opt/llvm/lib" ]]; then
    export PATH="/Users/qq/.homebrew/opt/llvm/bin:$PATH"
    export DYLD_LIBRARY_PATH="/Users/qq/.homebrew/opt/llvm/lib:${DYLD_LIBRARY_PATH:-}"
elif [[ -d "/opt/homebrew/opt/llvm/lib" ]]; then
    export PATH="/opt/homebrew/opt/llvm/bin:$PATH"
    export DYLD_LIBRARY_PATH="/opt/homebrew/opt/llvm/lib:${DYLD_LIBRARY_PATH:-}"
fi

mkdir -p "$BUILD_DIR"

LIB_FILES=()
while IFS= read -r f; do LIB_FILES+=("$f"); done < <(find "$ROOT/src/Zan/Gui" -name "*.zan" | sort)

echo "[1/2] 编译 Zan.Gui 性能基准 (-O2)..."
"$ZANC" "${LIB_FILES[@]}" "$ROOT/benchmarks/GuiBench.zan" --auto-stdlib -O2 -o "$BUILD_DIR/zan_gui_bench"

echo "[2/2] 运行性能基准..."
"$BUILD_DIR/zan_gui_bench"
