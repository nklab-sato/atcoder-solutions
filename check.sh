#!/bin/bash
# コンテスト開始前のチェック。使い方: ./check.sh
exec python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/check.py"
