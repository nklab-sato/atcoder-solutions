#!/bin/bash
# 愚直解との自動比較。使い方: ./stress.sh ABC/490/C.cpp
exec python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/stress.py" "$@"
