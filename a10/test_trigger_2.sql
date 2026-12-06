-- Run with the question #2 trigger already installed.
-- Exercise earned runs and outs separately, then verify rollback.
SET @can_rollback = (
    SELECT COUNT(*) = 2
    FROM information_schema.TABLES
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME IN ('pitching', 'teams')
      AND ENGINE = 'InnoDB'
);

START TRANSACTION;

SELECT p.teamID, p.p_ER, p.p_IPOuts, t.team_ER, t.team_IPOuts, t.team_ERA
INTO @team, @pitcher_er, @pitcher_outs, @team_er, @team_outs, @team_era
FROM pitching AS p
JOIN teams AS t USING (teamID, yearID)
WHERE p.playerID = 'deandi01' AND p.yearID = 1935 AND p.stint = 1;

SELECT SUM(p_ER), SUM(p_IPOuts)
INTO @sum_er, @sum_outs
FROM pitching
WHERE teamID = @team AND yearID = 1935;

SELECT @team_er AS stored_er_before, @team_outs AS stored_outs_before,
       @sum_er AS summed_er_before, @sum_outs AS summed_outs_before;

UPDATE pitching
SET p_ER = p_ER + 1
WHERE playerID = 'deandi01' AND yearID = 1935 AND stint = 1
  AND @can_rollback;

SELECT ROW_COUNT() INTO @er_rows;

SELECT 'Earned runs update' AS test,
       CASE
           WHEN NOT @can_rollback THEN 'SKIPPED: requires InnoDB tables'
           WHEN @er_rows = 1 AND team_ER = @sum_er + 1
                AND team_IPOuts = @sum_outs
                AND ABS(team_ERA - 27 * (@sum_er + 1) / NULLIF(@sum_outs, 0)) <= 0.005
           THEN 'PASS' ELSE 'FAIL'
       END AS result
FROM teams WHERE teamID = @team AND yearID = 1935;

UPDATE pitching
SET p_IPOuts = p_IPOuts + 1
WHERE playerID = 'deandi01' AND yearID = 1935 AND stint = 1
  AND @can_rollback;

SELECT ROW_COUNT() INTO @outs_rows;

SELECT 'Outs update' AS test,
       CASE
           WHEN NOT @can_rollback THEN 'SKIPPED: requires InnoDB tables'
           WHEN @outs_rows = 1 AND team_ER = @sum_er + 1
                AND team_IPOuts = @sum_outs + 1
                AND ABS(team_ERA - 27 * (@sum_er + 1) / NULLIF(@sum_outs + 1, 0)) <= 0.005
           THEN 'PASS' ELSE 'FAIL'
       END AS result
FROM teams WHERE teamID = @team AND yearID = 1935;

ROLLBACK;

SELECT 'Rollback' AS test,
       CASE
           WHEN NOT @can_rollback THEN 'SKIPPED: requires InnoDB tables'
           WHEN p.p_ER <=> @pitcher_er AND p.p_IPOuts <=> @pitcher_outs
                AND t.team_ER <=> @team_er AND t.team_IPOuts <=> @team_outs
                AND t.team_ERA <=> @team_era
           THEN 'PASS' ELSE 'FAIL'
       END AS result
FROM pitching AS p
JOIN teams AS t USING (teamID, yearID)
WHERE p.playerID = 'deandi01' AND p.yearID = 1935 AND p.stint = 1;
