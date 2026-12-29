#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
ZANC="${ZANC:-/Users/qq/Desktop/zan-lang/build/zanc}"
BUILD_DIR="$ROOT/build"

if [[ -d "/Users/qq/.homebrew/opt/llvm/lib" ]]; then
    export PATH="/Users/qq/.homebrew/opt/llvm/bin:$PATH"
    export DYLD_LIBRARY_PATH="/Users/qq/.homebrew/opt/llvm/lib:${DYLD_LIBRARY_PATH:-}"
    export ZAN_LLVM_LIB="/Users/qq/.homebrew/opt/llvm/lib/libLLVM.dylib"
elif [[ -d "/opt/homebrew/opt/llvm/lib" ]]; then
    export PATH="/opt/homebrew/opt/llvm/bin:$PATH"
    export DYLD_LIBRARY_PATH="/opt/homebrew/opt/llvm/lib:${DYLD_LIBRARY_PATH:-}"
    export ZAN_LLVM_LIB="/opt/homebrew/opt/llvm/lib/libLLVM.dylib"
fi

mkdir -p "$BUILD_DIR"

echo "[1/4] 构建纯 Zan 视图生成器 (tools/zan-gui-gen，零 Python 依赖)..."
GEN_FILES=()
while IFS= read -r f; do GEN_FILES+=("$f"); done < <(find "$ROOT/tools/gui_gen" -name "*.zan" | sort)
"$ZANC" "${GEN_FILES[@]}" --auto-stdlib --strict-null -O2 -o "$ROOT/tools/zan-gui-gen"
"$ROOT/tools/zan-gui-gen" --builtin-themes "$ROOT/src/Zan/Gui/Themes/BuiltinThemes.g.zan"

DEMO_FILES=()
while IFS= read -r f; do DEMO_FILES+=("$f"); done < <(find "$ROOT/examples/demo" -name "*.zan" | sort)

TEST_FILES=()
while IFS= read -r f; do TEST_FILES+=("$f"); done < <(find "$ROOT/tests" -name "*.zan" | sort)

echo "[2/4] 严格空检查 (--check-only --strict-null，zanc 自动触发 zan-gui-gen)..."
"$ZANC" "${DEMO_FILES[@]}" --auto-stdlib --pkg-dir "$ROOT" --check-only --strict-null
"$ZANC" "${DEMO_FILES[@]}" "${TEST_FILES[@]}" --auto-stdlib --pkg-dir "$ROOT" --check-only --strict-null

echo "[3/4] 编译并运行无头自动化测试 (--arc-guard --check-leaks)..."
"$ZANC" "${DEMO_FILES[@]}" "${TEST_FILES[@]}" --auto-stdlib --pkg-dir "$ROOT" --arc-guard --check-leaks -o "$BUILD_DIR/gui_headless_test"
"$BUILD_DIR/gui_headless_test"

echo "[4/4] 编译官方 Demo (-Oz 与 --arc-guard --check-leaks)..."
"$ZANC" "${DEMO_FILES[@]}" --auto-stdlib --pkg-dir "$ROOT" -Oz -o "$BUILD_DIR/zan_gui_demo"
"$ZANC" "${DEMO_FILES[@]}" --auto-stdlib --pkg-dir "$ROOT" --arc-guard --check-leaks -o "$BUILD_DIR/zan_gui_demo_debug"

ls -lh "$BUILD_DIR/zan_gui_demo" "$BUILD_DIR/zan_gui_demo_debug" "$BUILD_DIR/gui_headless_test" "$ROOT/tools/zan-gui-gen"
echo "构建与测试全部通过: $BUILD_DIR/zan_gui_demo"
