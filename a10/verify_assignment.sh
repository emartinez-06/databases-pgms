#!/usr/bin/env bash
set -euo pipefail

q4_only=false
if [[ ${1:-} == --q4 ]]; then
    q4_only=true
    shift
fi

if (( $# == 0 )); then
    printf 'Usage: bash %s [--q4] [mysql options] --database=YOUR_TEST_DB\n' "${0##*/}" >&2
    exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mysql_command=(mysql "$@" --batch --skip-column-names)

# The test changes are rolled back. Trigger definitions are installed by DDL.
if $q4_only; then
    table_names="'batting','pitching','people','fielding'"
    expected_tables=4
    trigger_name=relationships
    printf 'Installing the Q4 fielding trigger in the selected test database.\n'
else
    table_names="'batting','pitching','teams','leagues','divisions','people','fielding'"
    expected_tables=7
    trigger_name=
    printf 'Installing the four triggers in the selected test database.\n'
fi

table_count=$("${mysql_command[@]}" -e "
    SELECT COUNT(*) FROM information_schema.TABLES
    WHERE TABLE_SCHEMA = DATABASE() AND ENGINE = 'InnoDB'
      AND TABLE_NAME IN ($table_names);")
if [[ $table_count != "$expected_tables" ]]; then
    printf 'Select a test database with the required assignment tables using InnoDB.\n' >&2
    exit 2
fi

awk -v name="$trigger_name" '
    /^DELIMITER \/\// { block = $0 ORS; next }
    block != "" {
        block = block $0 ORS
        if (/^CREATE OR REPLACE TRIGGER /) selected = (name == "" || $5 == name)
        if (/^DELIMITER ;/) {
            if (selected) printf "%s", block
            block = ""
        }
    }
' martinez.sql | "${mysql_command[@]}"

failed=0
run_check() {
    local output
    if output=$("${mysql_command[@]}"); then
        printf '%s\n' "$output"
        if [[ $output == *FAIL* || $output == *SKIPPED* ]]; then
            failed=1
        fi
    else
        failed=1
    fi
}

if ! $q4_only; then
run_check <<'SQL'
START TRANSACTION;
SELECT COUNT(*) INTO @matching_rows
FROM batting AS b JOIN pitching AS p USING (playerID, yearID, stint)
WHERE b.playerID = 'deandi01' AND b.yearID = 1935 AND b.stint = 1;
DELETE FROM batting WHERE playerID = 'deandi01' AND yearID = 1935 AND stint = 1;
SELECT 'Q1 delete', IF(@matching_rows > 0 AND NOT EXISTS (
    SELECT 1 FROM pitching WHERE playerID = 'deandi01' AND yearID = 1935 AND stint = 1
), 'PASS', 'FAIL');
ROLLBACK;
SQL

printf 'Q2 team pitching totals\n'
run_check < test_trigger_2.sql

run_check <<'SQL'
START TRANSACTION;
SELECT NOT EXISTS (SELECT 1 FROM leagues WHERE lgID = 'QZ')
   AND NOT EXISTS (SELECT 1 FROM divisions WHERE lgID = 'QZ' AND divID = 'X')
   AND NOT EXISTS (SELECT 1 FROM teams WHERE teamID = 'ZZZ' AND yearID = 1935)
INTO @fresh_team;
INSERT INTO teams (teamID, yearID, lgID, divID)
SELECT 'ZZZ', 1935, 'QZ', 'X' WHERE @fresh_team;
SELECT 'Q3 new league and division', IF(@fresh_team AND EXISTS (
    SELECT 1 FROM leagues WHERE lgID = 'QZ'
) AND EXISTS (
    SELECT 1 FROM divisions WHERE lgID = 'QZ' AND divID = 'X'
), 'PASS', 'FAIL');
ROLLBACK;
SQL

fi

run_check <<'SQL'
START TRANSACTION;
SELECT NOT EXISTS (SELECT 1 FROM people WHERE playerID = 'testq4')
   AND NOT EXISTS (SELECT 1 FROM batting WHERE playerID = 'testq4')
   AND NOT EXISTS (SELECT 1 FROM fielding WHERE playerID = 'testq4')
   AND NOT EXISTS (SELECT 1 FROM pitching WHERE playerID = 'testq4')
INTO @fresh_player;
-- The fielding foreign key requires the parent row before AFTER INSERT runs.
INSERT INTO people (playerID)
SELECT 'testq4' WHERE @fresh_player;
INSERT INTO fielding (playerID, teamID, yearID, stint, position, f_G)
SELECT 'testq4', 'SLN', 1935, 1, 'SS', 10 WHERE @fresh_player;
INSERT INTO fielding (playerID, teamID, yearID, stint, position, f_G)
SELECT 'testq4', 'SLN', 1935, 1, 'P', 5 WHERE @fresh_player;
SELECT 'Q4 batting and pitching', IF(@fresh_player AND EXISTS (
    SELECT 1 FROM people WHERE playerID = 'testq4'
) AND EXISTS (
    SELECT 1 FROM batting
    WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935 AND b_G = 15
) AND EXISTS (
    SELECT 1 FROM pitching
    WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935 AND p_G = 5
), 'PASS', 'FAIL');
ROLLBACK;
SQL

exit "$failed"
