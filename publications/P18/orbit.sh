#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
cd "$(dirname "$0")"
"${CXX:-g++}" -std=c++17 -O3 orbit.cpp -o orbit
./orbit > orbit-actual.txt
diff -u orbit.txt orbit-actual.txt
sed -n 's/^free //p' orbit-actual.txt > orbit-free-actual.txt
diff -u flexible.txt orbit-free-actual.txt
awk '/^mixed /{print $2,$3}' orbit-actual.txt > orbit-mixed-actual.txt
awk '{print $1,$3}' flexible.txt > mixed-expected.txt
diff -u mixed-expected.txt orbit-mixed-actual.txt
sed -n 's/^ pairs /pairs /p' expected.txt > pairs-expected.txt
grep '^pairs ' orbit-actual.txt > pairs-actual.txt
diff -u pairs-expected.txt pairs-actual.txt
echo 'The six local profiles and all six variable-sign minima agree.'
