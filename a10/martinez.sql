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
DELETE FROM batting WHERE playerID='deandi01' AND yearID=1935;

-- After
SELECT playerID, yearID, stint FROM batting WHERE playerID='deandi01' AND yearID=1935;
SELECT playerID, yearID, stint FROM pitching WHERE playerID='deandi01' AND yearID=1935;
ROLLBACK;

-- 2. Write a trigger that will update the team_ER, team_IPOuts, and team_ERA field in teams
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
    IF (OLD.p_IPOuts <> NEW.p_IPOuts) OR
       (OLD.p_ER <> NEW.p_ER)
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
        t.team_ERA = 27 * totals.total_er / totals.total_outs;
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

-- 3. Write a trigger that will add the needed rows into the divisions table and the leagues
--  table if a row with a new divID is inserted into the teams table.
--  NOTE! The divisions table and the leagues table do not allow any attribute to be NULL.

-- Before
SELECT * FROM leagues WHERE lgID = 'QZ';
SELECT * FROM divisions WHERE lgID = 'QZ' AND divID = 'X';

-- Trigger
DELIMITER //
CREATE OR REPLACE TRIGGER update_div_lg
BEFORE INSERT ON teams
FOR EACH ROW
  BEGIN
    IF NEW.divID IS NOT NULL AND NEW.lgID IS NOT NULL THEN
      IF NOT EXISTS (
        SELECT 1 FROM leagues AS l WHERE l.lgID = NEW.lgID
      ) THEN
        INSERT INTO leagues (lgID, league_name, league_active)
        VALUES (NEW.lgID, 'New league', 1);
      END IF;

      IF NOT EXISTS (
        SELECT 1 FROM divisions AS d
        WHERE d.lgID = NEW.lgID AND d.divID = NEW.divID
      ) THEN
        INSERT INTO divisions(divID, lgID, divisions_name, divisions_active)
        VALUES (NEW.divID, NEW.lgID, 'New division', 1);
      END IF;
    END IF;
  END
//
DELIMITER ;

-- Modification
START TRANSACTION;

INSERT INTO teams (teamID, yearID, lgID, divID)
VALUES ('ZZZ', 1935, 'QZ', 'X');

-- After
SELECT * FROM leagues WHERE lgID = 'QZ';
SELECT * FROM divisions WHERE lgID = 'QZ' AND divID = 'X';

ROLLBACK;

-- 4. Write a trigger to maintain correct relationships between the fielding, pitching,
--  batting and people tables after inserts to the fielding table. In particular:
--    a. Anyone in the fielding table must be in the people table
--    b. Anyone in the fielding table should be in the batting table for the same team and year.
--    c. The total number of f_G for the player should be b_G in the batting table.
--       Note! This is not accurate, but is the condition for this problem.
--    d. If a player in the fielding table has position P, then they should be in the pitching
--       table for the same team and year and p_G should equal f_G.
--   For testing purposes, this query will need two insert statements and multiple queries 
--    to show it works. This problem counts double.

-- Before
SELECT playerID FROM people WHERE playerID = 'testq4';

SELECT position, f_G FROM fielding
WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935;

SELECT b_G FROM batting
WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935;

SELECT p_G FROM pitching
WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935;

-- Trigger
DELIMITER //
CREATE OR REPLACE TRIGGER relationships
AFTER INSERT on fielding
FOR EACH ROW
  BEGIN
    -- a.
    IF NOT EXISTS (
      SELECT 1
      FROM people as p
      WHERE p.playerID = NEW.playerID
      ) THEN
      INSERT INTO people(playerID) VALUES(NEW.playerID);
    END IF;

    -- b.
    IF NOT EXISTS (
      SELECT 1
      FROM batting as b
      WHERE b.playerID=NEW.playerID AND
            b.teamID=NEW.teamID     AND
            b.yearID=NEW.yearID
      ) THEN
      INSERT INTO batting(playerID, teamID, yearID, stint, b_G)
      VALUES(NEW.playerID, NEW.teamID, NEW.yearID, NEW.stint, NEW.f_G);
    END IF;

    -- c.
      UPDATE batting SET b_G = (
        SELECT SUM(f.f_G)
        FROM fielding as f
        WHERE f.playerID = NEW.playerID AND
              f.teamID = NEW.teamID     AND
              f.yearID = NEW.yearID
      )
      WHERE playerID = NEW.playerID AND
            teamID = NEW.teamID     AND
            yearID = NEW.yearID;
    -- d.
      IF NEW.position='P' THEN
        IF NOT EXISTS (
          SELECT 1
          FROM pitching as p
          WHERE p.playerID=NEW.playerID AND
                p.teamID = NEW.teamID   AND
                p.yearID = NEW.yearID
           ) THEN
          INSERT INTO pitching(playerID, teamID, yearID, stint, p_G)
          VALUES (NEW.playerID, NEW.teamID, NEW.yearID, NEW.stint, NEW.f_G);
        ELSE
          UPDATE pitching
          SET p_G = NEW.f_G
          WHERE playerID=NEW.playerID AND
                teamID = NEW.teamID   AND
                yearID = NEW.yearID;
        END IF;
    END IF;
  END
//
DELIMITER ;

-- Modification
START TRANSACTION;

INSERT INTO fielding (playerID, teamID, yearID, stint, position, f_G)
VALUES ('testq4', 'SLN', 1935, 1, 'SS', 10);

INSERT INTO fielding (playerID, teamID, yearID, stint, position, f_G)
VALUES ('testq4', 'SLN', 1935, 1, 'P', 5);

-- After
SELECT playerID FROM people WHERE playerID = 'testq4';

SELECT position, f_G FROM fielding
WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935;

SELECT b_G FROM batting
WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935;

SELECT p_G FROM pitching
WHERE playerID = 'testq4' AND teamID = 'SLN' AND yearID = 1935;

ROLLBACK;





