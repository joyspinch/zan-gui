#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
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

echo "[1/4] 预编译 examples/demo 视图 -> build/generated/demo/..."
python3 "$ROOT/tools/compile_views.py" "$ROOT/examples/demo" "$BUILD_DIR/generated/demo" "Zan.Gui.Demo"

python3 "$ROOT/tools/compile_views.py" "$ROOT/tests/fixtures/css" "$BUILD_DIR/generated/css-test" "Zan.Gui.Tests" --no-entry

LIB_FILES=()
while IFS= read -r f; do LIB_FILES+=("$f"); done < <(find "$ROOT/src/Zan/Gui" -name "*.zan" | sort)

DEMO_FILES=()
while IFS= read -r f; do DEMO_FILES+=("$f"); done < <(find "$ROOT/examples/demo" "$BUILD_DIR/generated/demo" -name "*.zan" | sort)

TEST_VIEW_FILES=()
while IFS= read -r f; do
    if [[ "$(basename "$f")" != "Entry.g.zan" ]]; then
        TEST_VIEW_FILES+=("$f")
    fi
done < <(find "$ROOT/examples/demo" "$BUILD_DIR/generated/demo" -name "*.zan" | sort)

TEST_FILES=()
while IFS= read -r f; do TEST_FILES+=("$f"); done < <(find "$ROOT/tests" "$BUILD_DIR/generated/css-test" -name "*.zan" | sort)

echo "[2/4] 严格空检查 (--check-only --strict-null)..."
"$ZANC" "${LIB_FILES[@]}" "${DEMO_FILES[@]}" --auto-stdlib --check-only --strict-null
"$ZANC" "${LIB_FILES[@]}" "${TEST_VIEW_FILES[@]}" "${TEST_FILES[@]}" --auto-stdlib --check-only --strict-null

echo "[3/4] 编译并运行无头自动化测试 (--arc-guard --check-leaks)..."
"$ZANC" "${LIB_FILES[@]}" "${TEST_VIEW_FILES[@]}" "${TEST_FILES[@]}" --auto-stdlib --arc-guard --check-leaks -o "$BUILD_DIR/gui_headless_test"
"$BUILD_DIR/gui_headless_test"

echo "[4/4] 编译官方 Demo (-Oz 与 --arc-guard --check-leaks)..."
"$ZANC" "${LIB_FILES[@]}" "${DEMO_FILES[@]}" --auto-stdlib -Oz -o "$BUILD_DIR/zan_gui_demo"
"$ZANC" "${LIB_FILES[@]}" "${DEMO_FILES[@]}" --auto-stdlib --arc-guard --check-leaks -o "$BUILD_DIR/zan_gui_demo_debug"

ls -lh "$BUILD_DIR/zan_gui_demo" "$BUILD_DIR/zan_gui_demo_debug" "$BUILD_DIR/gui_headless_test"
echo "构建与测试全部通过: $BUILD_DIR/zan_gui_demo"
