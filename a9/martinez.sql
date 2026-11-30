-- Erick Martinez
-- Assignment 9

-- 1. Use subquery 1 in a recursive CTE to determin
-- the dense ranks of players with respect to home runs
-- for the Detroit Tigers in 2013. Although subquery 1
-- technically returns a dag, you can treat it as a tree.
WITH RECURSIVE
edges AS (
SELECT b0.playerID as src_player, b0.b_HR as src_hr, b1.playerID as dest_player, b1.b_HR as dest_hr
FROM batting b0, batting b1
WHERE b0.teamID=b1.teamID AND
      b0.yearID=b1.yearID AND
      b0.teamID='DET' AND b0.yearID=2013 AND
      b1.b_HR = (
        SELECT MAX(b2.b_HR)
        FROM batting b2
        WHERE b2.teamID=b0.teamID AND
              b2.yearID=b0.yearID AND
              b2.b_HR > 0 AND b0.b_HR > b2.b_HR
      )
ORDER BY b1.playerID
),
t AS (
  SELECT playerID, b_HR AS hr, 1 AS rnk
  FROM batting b
  WHERE teamID='DET' AND yearID=2013 AND
  b_HR = (
    SELECT MAX(b2.b_HR)
    FROM batting b2
    WHERE b2.teamID=b.teamID AND
          b2.yearID=b.yearID
  )
  UNION
  SELECT e.dest_player, e.dest_hr, t.rnk + 1
  FROM t JOIN edges e ON t.playerID=e.src_player AND t.hr=e.src_hr
)
SELECT *
FROM t;


-- 2. Use subquery 2 in a recursive CTE to determine the
-- dense ranks of players with respect to home runs for
-- the Detroit Tigers in 2013.
WITH RECURSIVE
edges AS (
SELECT b0.playerID as src_player, b0.b_HR as src_hr, b1.playerID as dest_player, b1.b_HR as dest_hr
FROM batting b0, batting b1
WHERE b0.teamid = b1.teamid AND
      b0.yearid=b1.yearid AND b0.teamid = 'DET' AND
      b0.yearid = 2013 AND b1.b_HR > 0
 AND b0.b_HR > b1.b_HR
),
t AS(
SELECT playerID, b_HR AS hr, 1 AS rnk
  FROM batting b
  WHERE teamID='DET' AND yearID=2013 AND
  b_HR = (
    SELECT MAX(b2.b_HR)
    FROM batting b2
    WHERE b2.teamID=b.teamID AND
          b2.yearID=b.yearID
  )
  UNION
  SELECT e.dest_player, e.dest_hr, t.rnk + 1
  FROM t JOIN edges e ON t.playerID=e.src_player AND t.hr=e.src_hr

)
SELECT playerID, hr, MAX(rnk) AS rnk
from t
GROUP BY playerID, hr;
-- 3. Use subquery 3 in a recursive CTE to find all of
-- the nodes that are in a cycle.

-- 4. Use DENSE_RANK in a window function to determine
-- the dense ranks of players with respect to home runs
-- for the Detroit Tigers in 2013.

-- 5. Find the names of all players who won the AL batting
-- title 3 years in a row (or more). To win the batting
-- title requires:
--   - 450 or more atbats (b_AB)
--   - your average (b_H/b_AB) must be higher than
--    anyone else
--   - Only atbats playing for American League
--    (teams.lgid = 'AL') teams count.



-- subquery 1
SELECT b0.playerid, b0.b_HR, b1.playerid, b1.b_HR
FROM batting b0, batting b1
WHERE b0.teamid = b1.teamid AND
      b0.yearid=b1.yearid AND
      b0.teamid = 'DET' AND b0.yearid = 2013 AND
      b1.b_HR =
        (SELECT MAX(b_HR)
        FROM batting b2
        WHERE b2.teamid = b0.teamid AND
        b2.yearid = b0.yearid AND b2.b_HR > 0 AND
        b0.b_HR > b2.b_HR)
ORDER BY b1.playerid;


-- subquery 2
SELECT b0.playerid, b0.b_HR, b1.playerid, b1.b_HR
FROM batting b0, batting b1
WHERE b0.teamid = b1.teamid AND
      b0.yearid=b1.yearid AND b0.teamid = 'DET' AND
      b0.yearid = 2013 AND b1.b_HR > 0
 AND b0.b_HR > b1.b_HR;


-- subquery 3
WITH RECURSIVE g AS (
        SELECT b0.playerid as src, b1.playerid as dest
        FROM batting b0, batting b1
        WHERE b0.teamid = b1.teamid AND
              b0.yearid=b1.yearid AND
              b0.teamid = 'DET' AND
              (b0.yearid = 2013 OR b0.yearid = 2014) AND
              b1.b_HR =
                (SELECT MAX(b_HR)
                FROM batting b2
                WHERE b2.teamid = b0.teamid AND
                b2.yearid = b0.yearid AND b2.b_HR > 0 AND
                b0.b_HR > b2.b_HR);
