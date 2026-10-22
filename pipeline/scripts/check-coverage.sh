#!/usr/bin/env bash
# Verifies JaCoCo line and branch coverage against defined thresholds.
set -Eeuo pipefail

MIN_LINE_COVERAGE=80
MIN_BRANCH_COVERAGE=70

while [[ $# -gt 0 ]]; do
  case $1 in
    --min-line)
      MIN_LINE_COVERAGE="$2"
      shift 2
      ;;
    --min-branch)
      MIN_BRANCH_COVERAGE="$2"
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done

echo "Verifying test coverage against gates (Line >= ${MIN_LINE_COVERAGE}%, Branch >= ${MIN_BRANCH_COVERAGE}%)..."

if [ -f "app/novapay-backend/target/site/jacoco/jacoco.csv" ]; then
  JACOCO_CSV="app/novapay-backend/target/site/jacoco/jacoco.csv"
elif [ -f "target/site/jacoco/jacoco.csv" ]; then
  JACOCO_CSV="target/site/jacoco/jacoco.csv"
else
  JACOCO_CSV="app/novapay-backend/target/site/jacoco/jacoco.csv"
fi

if [ ! -f "$JACOCO_CSV" ]; then
  echo "Error: JaCoCo CSV report not found at ${JACOCO_CSV}. Run './mvnw test' first." >&2
  exit 1
fi

python3 -c "
import csv, sys

csv_path = '$JACOCO_CSV'
min_line = float('$MIN_LINE_COVERAGE')
min_branch = float('$MIN_BRANCH_COVERAGE')

with open(csv_path) as f:
    reader = csv.DictReader(f)
    missed_lines = 0
    covered_lines = 0
    missed_branches = 0
    covered_branches = 0
    for row in reader:
        missed_lines += int(row['LINE_MISSED'])
        covered_lines += int(row['LINE_COVERED'])
        missed_branches += int(row['BRANCH_MISSED'])
        covered_branches += int(row['BRANCH_COVERED'])

total_lines = missed_lines + covered_lines
total_branches = missed_branches + covered_branches

line_pct = (covered_lines / total_lines * 100) if total_lines else 100
branch_pct = (covered_branches / total_branches * 100) if total_branches else 100

print(f'Actual Line Coverage  : {line_pct:.2f}% (Threshold: {min_line}%)')
print(f'Actual Branch Coverage: {branch_pct:.2f}% (Threshold: {min_branch}%)')

if line_pct < min_line or branch_pct < min_branch:
    print('COVERAGE GATE FAILED: Measured coverage is below required threshold.', file=sys.stderr)
    sys.exit(1)
else:
    print('COVERAGE GATE PASSED: All coverage thresholds satisfied.')
"
