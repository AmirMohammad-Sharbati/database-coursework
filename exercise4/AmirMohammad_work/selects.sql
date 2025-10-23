-- General rule: Making index on columns which is filtered or joined on frequently (especially FKs)
-- Foreign key columns (the referencing side) are not automatically indexed.
-- Adding indexes on referencing columns helps joins/filters.

-- 1) Rank of referees ordered by most average ratings: id, fn, ln and avg_rating
SELECT r.id, h.first_name_en, h.last_name_en, avg_data.avg_rating
FROM (
    SELECT referee_id, ROUND(AVG(rating)::numeric, 4) AS avg_rating
    FROM (
        SELECT main_referee_id AS referee_id, rating_mr AS rating FROM match_referee_team
        UNION ALL
        SELECT assistant1_referee_id, rating_asr1 FROM match_referee_team
        UNION ALL
        SELECT assistant2_referee_id, rating_asr2 FROM match_referee_team
        UNION ALL
        SELECT fourth_referee_id, rating_fr FROM match_referee_team
        UNION ALL
        SELECT observer_referee_id, rating_obr FROM match_referee_team
    ) AS all_ratings
    GROUP BY referee_id
) AS avg_data
JOIN referee r ON avg_data.referee_id = r.id
JOIN human h ON r.nationalID_or_passport = h.nationalID_or_passport
ORDER BY avg_rating DESC;

-- NO DIFFERENCE: index on referee_ids in match_referee_team 
CREATE INDEX mrt_main ON match_referee_team (main_referee_id);
CREATE INDEX mrt_assistant1 ON match_referee_team (assistant1_referee_id);
CREATE INDEX mrt_assistant2 ON match_referee_team (assistant2_referee_id);
CREATE INDEX mrt_fourth ON match_referee_team (fourth_referee_id);
CREATE INDEX mrt_observer ON match_referee_team (observer_referee_id);


---- 2) Team (only one team) with most monthly_salary in each season (The most wasteful teams of each season)
SELECT DISTINCT ON (pt.season_id) pt.season_id, t.name AS team_name, SUM(pt.monthly_salary) AS total_salary 
FROM player_team pt JOIN team t ON pt.team_id = t.id
GROUP BY t.name, pt.season_id
ORDER BY pt.season_id, total_salary DESC;

-- NO DIFFERENCE : index on team_id and monthly_salary in table player_team
CREATE INDEX team_id_player_team ON player_team(team_id);
CREATE INDEX monthly_salary_player_team ON player_team(monthly_salary);
DROP INDEX team_id_player_team, monthly_salary_player_team;


-- 3) Which 10 teams have the most average possession in all matches?
SELECT tg.team_id, team.name AS team_name, ROUND(AVG(tgs.possession_pct), 2) AS avg_possession_pct
FROM team_game_stats AS tgs JOIN team_game AS tg ON tgs.team_game_id = tg.id
JOIN team ON tg.team_id = team.id
GROUP BY tg.team_id, team.name
ORDER BY avg_possession_pct DESC LIMIT 10;

-- NO DIFFERENCE: index on possession in tg_stats and team_id in team_game
CREATE INDEX team_id_team_game ON team_game(team_id);
CREATE INDEX tg_stats_poss ON team_game_stats(possession_pct);


----- 4) Which stadium has played the most games? -------------------------
SELECT stadium_name, COUNT(stadium_name) AS count FROM game
GROUP BY stadium_name 
ORDER BY count DESC LIMIT 5;

-- +++ GOOD +++ index on stadium_name in table game (table 8)
CREATE INDEX stadium_name_game ON game(stadium_name);
DROP INDEX stadium_name_game;


----- 5) list of players for a given team in a given season ---------------
SELECT p.id, h.first_name_en, h.last_name_en, pt.monthly_salary
FROM player_team pt
JOIN player p ON pt.player_id = p.id
JOIN human h ON p.nationalID_or_passport = h.nationalID_or_passport
WHERE pt.team_id = 5 AND pt.season_id = 5;
 