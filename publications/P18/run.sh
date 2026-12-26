#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
cd "$(dirname "$0")"
"${CXX:-g++}" -std=c++17 -O3 ${OMPFLAGS:-} blocks.cpp -o blocks
"${CXX:-g++}" -std=c++17 -O3 exact.cpp -o exact
python3 verify.py > actual.txt
diff -u expected.txt actual.txt
echo 'Primary verification passed.'
python3 shifts.py > shifts-actual.txt
diff -u shifts.txt shifts-actual.txt
"${CXX:-g++}" -std=c++17 -O3 half.cpp -o half
./half > half-actual.txt
diff -u shifts-actual.txt half-actual.txt
echo 'Local shift checks passed.'
python3 flexible.py > flexible-actual.txt
diff -u flexible.txt flexible-actual.txt
echo 'Variable-sign counts passed.'
if [ "${1:-}" = audit ]; then
    python3 audit.py > audit-actual.txt
    diff -u audit.txt audit-actual.txt
    python3 compare.py actual.txt audit-actual.txt
fi
