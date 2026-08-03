#!/usr/bin/env bash
# Test job VALIDATE_CLEAN tren may local (mo phong lai dung 3 buoc cua
# Hadoop Streaming: map -> shuffle/sort -> reduce), khong can cluster that.
#
# Cach dung:
#   bash test_validate_clean_local.sh patients_with_id.csv
set -e

INPUT=${1:-patients_with_id.csv}
OUTPUT=clean_patients.jsonl

cat "$INPUT" | python3 mapper_validate_clean.py | sort | python3 reducer_validate_clean.py > "$OUTPUT"

echo "Da ghi ket qua vao $OUTPUT"
wc -l "$OUTPUT"
