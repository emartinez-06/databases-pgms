-- Erick Martinez
-- Assignment 9

-- 1. Use subquery 1 in a recursive CTE to determin
-- the dense ranks of players with respect to home runs
-- for the Detroit Tigers in 2013. Although subquery 1
-- technically returns a dag, you can treat it as a tree.

WITH RECURSIVE rec_hr(playerID, hr, rnk) as (
  SELECT playerID, b_HR, 1
  FROM batting 
  WHERE teamID='DET' AND
        yearID=2013  AND
        b_HR = (SELECT MAX(b_HR)
                FROM batting
                WHERE teamID='DET' AND
                      yearID=2013
                )
  UNION
  SELECT edges.dest_p, edges.dest_hr, r.rnk + 1
  FROM rec_hr AS r, (SELECT b0.playerID as src_p,
                            b0.b_HR     as src_hr,
                            b1.playerID as dest_p,
                            b1.b_HR     as dest_hr
                      FROM batting b0, batting b1
                      WHERE b0.teamID=b1.teamID AND
                            b0.yearID=b1.yearID AND
                            b0.teamID='DET'     AND 
                            b0.yearID=2013      AND
                            b1.b_HR = 
                              (SELECT MAX(b2.b_HR)
                              FROM batting b2
                              WHERE b2.teamID=b0.teamID AND
                                    b2.yearID=b0.yearID AND
                                    b2.b_HR > 0         AND
                                    b0.b_HR > b2.b_HR
                              )
                      ) AS edges
  WHERE edges.src_p = r.playerID AND
        edges.src_hr = r.hr
  )
SELECT playerID, hr, rnk
FROM rec_hr;


-- 2. Use subquery 2 in a recursive CTE to determine the
-- dense ranks of players with respect to home runs for
-- the Detroit Tigers in 2013.

WITH RECURSIVE rec_hr(playerID, hr, rnk) as (
  SELECT playerID, b_HR, 1
  FROM batting 
  WHERE teamID='DET' AND
        yearID=2013  AND
        b_HR = (SELECT MAX(b_HR)
                FROM batting
                WHERE teamID='DET' AND
                      yearID=2013
                )
  UNION
  SELECT edges.dest_p, edges.dest_hr, r.rnk + 1
  FROM rec_hr AS r, (SELECT b0.playerID as src_p,
                            b0.b_HR     as src_hr,
                            b1.playerID as dest_p,
                            b1.b_HR     as dest_hr
                    FROM batting b0, batting b1
                    WHERE b0.teamID=b1.teamID AND
                          b0.yearID=b1.yearID AND
                          b0.teamID='DET'     AND
                          b0.yearID=2013      AND
                          b1.b_HR > 0         AND
                          b0.b_HR > b1.b_HR
                      ) AS edges
  WHERE edges.src_p = r.playerID AND
        edges.src_hr = r.hr
  )
SELECT playerID, hr, MAX(rnk) AS rnk
FROM rec_hr
GROUP BY playerID, hr;
ORDER BY rnk, playerID;

-- 3. Use subquery 3 in a recursive CTE to find all of
-- the nodes that are in a cycle.
WITH RECURSIVE
given as (
SELECT b0.playerid AS src, b1.playerid AS dest
  FROM batting b0, batting b1
  WHERE b0.teamid = b1.teamid AND
        b0.yearid = b1.yearid AND
        b0.teamid = 'DET'     AND 
        (b0.yearid = 2013 OR b0.yearid = 2014) AND
        b1.b_HR = (
          SELECT MAX(b_HR)
          FROM batting b2
          WHERE b2.teamid = b0.teamid AND
          b2.yearid = b0.yearid       AND
          b2.b_HR > 0                 AND
          b0.b_HR > b2.b_HR
      )
),
g(src, dest) AS (
  SELECT src, dest
  FROM given

  UNION

  SELECT g.src, given.dest 
  FROM g, given
  WHERE g.dest=given.src
)
SELECT src as player ID
FROM g
WHERE src = dest;




-- 4. Use DENSE_RANK in a window function to determine
-- the dense ranks of players with respect to home runs
-- for the Detroit Tigers in 2013.
WITH t(id, hr) as (
  SELECT playerid, b_hr
  FROM batting
  WHERE teamid='DET' and yearid=2013
)
SELECT id, hr, DENSE_RANK() OVER (ORDER BY hr DESC) AS rnk
FROM t
ORDER BY hr DESC, id;

-- 5. Find the names of all players who won the AL batting
-- title 3 years in a row (or more). To win the batting
-- title requires:
--   - 450 or more atbats (b_AB)
--   - your average (b_H/b_AB) must be higher than
--    anyone else
--   - Only atbats playing for American League
--    (teams.lgid = 'AL') teams count.

WITH
aggregate AS (
  SELECT b.playerID, yearID, SUM(b.b_H) AS hits, SUM(b.b_AB) AS atbats
  FROM batting b JOIN teams USING (teamID, yearID)
  WHERE teams.lgID='AL'
  GROUP BY playerID, yearID
  HAVING SUM(b.b_AB) >= 450
),
winners AS (
  SELECT a.playerID, a.yearID
  FROM aggregate a LEFT JOIN aggregate cmp ON
    a.yearid = cmp.yearid      AND
    a.playerID != cmp.playerID AND
    a.atbats * cmp.hits >= a.hits * cmp.atbats
  WHERE cmp.playerID IS NULL
),
islands AS (
  SELECT playerID,
         yearID - ROWS_NUMBER() OVER (
              PARTITION BY playerID ORDER BY yearID
         ) as isle
  FROM winners
)
SELECT CONCAT(p.namefirst, ' ', p.nameLast) AS name
FROM people p
WHERE p.playerID IN (
  SELECT playerID
  FROM islands
  GROUP BY playerID, isle
  HAVING COUNT(*) >= 3
);
