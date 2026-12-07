#!/bin/sh
# Focused EP6 workforce, advisor and saturated-hauling regression.
set -e
T=${TMPDIR:-/tmp}
export ASAN_OPTIONS=detect_leaks=0
cc ${BORE_HOST_SANITIZER_FLAGS:-} -O1 -g -Wall -Wextra -Wno-misleading-indentation -Wno-unused-function -fsanitize=address,undefined -fno-sanitize-recover=undefined -o "$T/tkwork" tools/test_kingwork.c
"$T/tkwork"
