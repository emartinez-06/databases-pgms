# Each of these queries has multiple parts. You will be expected to provide each part

## Query showing state of the DBMS

## Trigger for change

## Modification statements needed

## Query showing new state of the DBMS

1.Write a trigger that will remove the corresponding row from the pitching table if a row is deleted from the batting table.

1. Write a trigger that will update the team_ERA, team_IPOuts and team_ERA field in teams if either the p_IPOuts attribute or the p_ER attribute is updated in the pitching table. The formula for p_ERA is p_ER*27/p_IPOuts.

2. Write a trigger that will add the needed rows into the divisions table and the leagues table if a row with a new divID is inserted into the teams table. NOTE! The divisions table and the leagues table do not allow any attribute to be NULL.

3. Write a trigger to maintain correct relationships between the fielding, pitching, batting and people tables after inserts to the fielding table. In particular:

- Anyone in the fielding table must be in the people table
- Anyone in the fielding table should be in the batting table for the same team and year.
- The total number of f_G for the player should be b_G in the batting table. Note! This is not accurate, but is the condition for this problem.
- If a player in the fielding table has position P, then they should be in the pitching table for the same team and year and p_G should equal f_G.
For testing purposes, this query will need two insert statements and multiple queries to show it works. This problem counts double.
