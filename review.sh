#!/bin/bash
# 終了後の復習。使い方: ./review.sh 490 / ./review.sh / ./review.sh done 490 c
exec python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/review.py" "$@"
