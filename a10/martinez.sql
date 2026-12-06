--  Erick Martinez
--  Assignment 10

-- 1. Write a trigger that will remove the corresponding row from the pitching table
--  if a row is deleted from the batting table.

-- Before
SELECT playerID, yearID, stint FROM batting WHERE playerID='deandi01' AND yearID=1935;
SELECT playerID, yearID, stint FROM pitching WHERE playerID='deandi01' AND yearID=1935;

-- Trigger
DELIMITER // 
CREATE OR REPLACE TRIGGER delete_user
AFTER DELETE ON batting
FOR EACH ROW 
  BEGIN
    DELETE
    FROM pitching
    WHERE playerID=OLD.playerID AND
          yearID=OLD.yearID     AND
          stint=OLD.stint;
  END
  //
DELIMITER ;

-- Modification
START TRANSACTION;
DELETE FROM batting WHERE playerID='ruthba01' AND yearID=1935;

-- After
SELECT playerID, yearID, stint FROM batting WHERE playerID='deandi01' AND yearID=1935;
SELECT playerID, yearID, stint FROM pitching WHERE playerID='deandi01' AND yearID=1935;
ROLLBACK;

-- 2. Write a trigger that will update the team_ERA and team_IPOuts field in teams
--  if either the p_IPOuts attribute or the p_ER attribute is updated in the pitching table.
--   The formula for p_ERA is p_ER*27/p_IPOuts

-- Before
SELECT p.p_ER, t.team_ER, t.team_IPOuts, t.team_ERA
FROM pitching as p JOIN teams as t USING(teamID, yearID)
WHERE p.playerID='deandi01' AND p.yearID=1935 AND p.stint = 1;

-- Trigger
DELIMITER // 
CREATE OR REPLACE TRIGGER update_team_ERA_IPOuts
AFTER UPDATE ON pitching
FOR EACH ROW
  BEGIN
    IF NOT (OLD.p_IPOuts <=> NEW.p_IPOuts) OR
       NOT (OLD.p_ER <=> NEW.p_ER)
    THEN
    UPDATE teams as t
    JOIN (
      SELECT teamID,
             yearID,
            SUM(p_IPOuts) as total_outs,
            SUM(p_ER) as total_er
      FROM pitching
      WHERE teamID=NEW.teamID AND yearID=NEW.yearID
      GROUP BY teamID, yearID
    ) AS totals ON (totals.teamID=t.teamID AND totals.yearID=t.yearID)
    SET t.team_IPOuts = totals.total_outs,
        t.team_ER = totals.total_er,
        t.team_ERA = 27 * totals.total_er / NULLIF(totals.total_outs, 0);
    END IF;
  END
//
DELIMITER ;

-- Modification
START TRANSACTION;
UPDATE pitching
SET p_ER = p_ER + 1
WHERE playerID='deandi01' AND yearID=1935 AND stint = 1;

-- AFTER
SELECT p.p_ER, t.team_ER, t.team_IPOuts, t.team_ERA
FROM pitching as p JOIN teams as t USING(teamID, yearID)
WHERE p.playerID='deandi01' AND p.yearID=1935 AND p.stint = 1;

ROLLBACK;


