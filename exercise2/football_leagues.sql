-- These are for rechecking:
DROP TABLE IF EXISTS 
	league,
    season,
    team,
    weekk,
    human,
    player,
    stadium,
    game,
    player_team,
    season_team,
    staff,
    team_game,
    team_game_player_list,
    staff_assignment,
    match_event_players,
    match_event_staff,
    team_game_stats,
    referee,
    referee_committee,
    match_referee_team,
    transfer;

DROP TYPE IF EXISTS
	role_type,
	event_type;

	
CREATE TABLE league (
    name    TEXT PRIMARY KEY
);


CREATE TABLE season (
    id   			SERIAL 		PRIMARY KEY,
    league_name 	TEXT   		NOT NULL REFERENCES league(name) ON DELETE CASCADE,
    name       		VARCHAR(20) NOT NULL, -- for example 1403-1404
	UNIQUE (league_name, name)
);


CREATE TABLE team (
    id				SERIAL	PRIMARY KEY,
    name			TEXT 	UNIQUE NOT NULL,
    founded_date  	DATE	NOT NULL,
    city          	TEXT	NOT NULL
);


CREATE TABLE weekk (
	week_number		SMALLINT 	NOT NULL,
	season_id		INT			NOT NULL REFERENCES season(id),
	data			DATERANGE	NOT NULL, -- Something like '[2024-01-01,2024-12-31]',
	PRIMARY KEY (week_number, season_id)
);


CREATE TABLE human (
	nationalID_or_passport	VARCHAR(15) PRIMARY KEY,
		CHECK (
        (nationalID_or_passport ~ '^[0-9]{10}$') OR	-- natioanl id (کد ملی) -> just check that it has 10 digits
        (nationalID_or_passport ~ '^[A-Z0-9]{8,12}$')	-- passport number  -> I don't know the format of pssport number.. just simple check
    ), -- This is a very simple check. We need to do more checks for real validation.
	
	first_name_fa		TEXT	NOT NULL,
    last_name_fa		TEXT	NOT NULL,
    first_name_en		TEXT	NOT NULL,
    last_name_en		TEXT	NOT NULL,
    birth_date			DATE	NOT NULL,
    home_address		TEXT,
    nationality			TEXT	NOT NULL
);


CREATE TABLE player (
    id						INT 		PRIMARY KEY,
    nationalID_or_passport	VARCHAR(15)	UNIQUE NOT NULL REFERENCES human(nationalID_or_passport),
    federation_card_date	DATE		NOT NULL,
	current_team_id			INT			REFERENCES team(id)
);


CREATE TABLE stadium (
    name   				TEXT 	PRIMARY KEY,
    city 				TEXT 	NOT NULL,
    address				TEXT 	NOT NULL,
    capacity			INT		NOT NULL,
	facilities			TEXT	NOT NULL,			
    level         		CHAR(1)	NOT NULL DEFAULT 'C' 
		CHECK (level IN ('A','B','C')),
    ticket_price  		INT,
	approved_federation	BOOLEAN
);


CREATE TABLE game (
    id				SERIAL	PRIMARY KEY,
	
	week_number		INT		NOT NULL,
	season_id		INT		NOT NULL,
	FOREIGN KEY (week_number, season_id) REFERENCES weekk(week_number, season_id) ON DELETE CASCADE,
	
	home_team_id	INT 	NOT NULL REFERENCES team(id),
    away_team_id	INT 	NOT NULL REFERENCES team(id),
	CHECK (home_team_id <> away_team_id), -- Prevent a team from playing against itself

    stadium_name	TEXT	NOT NULL REFERENCES stadium(name),
	date			DATE 	NOT NULL,
    time			TIME,
	result 			TEXT	CHECK (result ~ '^[0-9]+-[0-9]+$') -- So the result is something like 11-3 (11 is for home team) 
);


CREATE TABLE player_team (
    player_id_in_team	SERIAL	PRIMARY KEY,
    player_id			INT 	NOT NULL REFERENCES player(id),

	team_id				INT		NOT NULL REFERENCES team(id),
	season_id			INT		NOT NULL REFERENCES season(id),
	
    monthly_salary		INT		NOT NULL,
	terminated_date		DATE, 	-- If it is null, it means the contract has not been terminated.
    UNIQUE (player_id, team_id, season_id)
);


CREATE TABLE season_team ( -- This is the table of team ranks in season
	season_id      	INT 		NOT NULL REFERENCES season(id)	ON DELETE CASCADE,
    team_id        	INT 		NOT NULL REFERENCES team(id) 	ON DELETE CASCADE,
	team_score		SMALLINT	NOT NULL DEFAULT 0,
	rank			SMALLINT	NOT NULL DEFAULT 1,
	PRIMARY KEY(season_id, team_id)
);


-- ENUM definition for different staff roles
CREATE TYPE role_type AS ENUM('head_coach', 'coach', 'doctor', 'team_supervisor');

CREATE TABLE staff (
	id						INT			PRIMARY KEY,
	nationalID_or_passport	VARCHAR(15)	UNIQUE NOT NULL REFERENCES human(nationalID_or_passport),
    federation_card_date	DATE		NOT NULL,
	role 					role_type	NOT NULL,
	current_team_id			INT			REFERENCES team(id)
); 


CREATE TABLE team_game (
	id 			SERIAL		PRIMARY KEY,
	team_id		INT			NOT NULL	REFERENCES team(id),
	game_id		INT			NOT NULL 	REFERENCES game(id) ON DELETE CASCADE,
	team_point	SMALLINT	CHECK (team_point IS NULL OR team_point IN (0, 1, 3)),
	UNIQUE (team_id, game_id)
);


CREATE TABLE team_game_player_list (
	team_game_id	INT 		NOT NULL REFERENCES team_game(id),
    player_id   	INT 		NOT NULL REFERENCES player(id),
    role        	VARCHAR(10)	NOT NULL CHECK (role IN ('starter','sub')),
    PRIMARY KEY(team_game_id, player_id)
);


CREATE TABLE staff_assignment (
    team_game_id	INT 		NOT NULL REFERENCES team_game(id),
    staff_id   		INT			NOT NULL REFERENCES staff(id),
    role    		role_type	NOT NULL,
    PRIMARY KEY(team_game_id, staff_id)
);


CREATE TYPE event_type AS ENUM('foul', 'penalty_goal', 'normal_goal', 'direct_red_card', 
	'yellow_card', 'second_yellow_card_(red_card)', 'substitute_in', 'substitute_out');

CREATE TABLE match_event_players (
	player_id		INT			NOT NULL REFERENCES player(id),
	team_game_id	INT 		NOT NULL REFERENCES team_game(id),
	event_type		event_type	NOT NULL,
    time			TIME		NOT NULL,
    PRIMARY KEY (player_id, team_game_id, event_type, time)
);


CREATE TABLE match_event_staff (
	staff_id		INT			NOT NULL REFERENCES staff(id),
	team_game_id	INT 		NOT NULL REFERENCES team_game(id),
	event_type		event_type	NOT NULL  -- Different event types compared to players
		CHECK (event_type in ('direct_red_card', 'yellow_card', 'second_yellow_card_(red_card)')),
    time			TIME		NOT NULL,
    PRIMARY KEY (staff_id, team_game_id, event_type, time)
);


CREATE TABLE team_game_stats (
    team_game_id		INT 		REFERENCES team_game(id) ON DELETE CASCADE,
    possession_pct		SMALLINT	NOT NULL,
    passes				SMALLINT	NOT NULL,
    successful_passes 	SMALLINT	NOT NULL,
    big_chances			SMALLINT	NOT NULL,
    corners				SMALLINT 	NOT NULL,
	offsides			SMALLINT	NOT NULL,
    shots				SMALLINT	NOT NULL,
	PRIMARY KEY (team_game_id)
);


CREATE TABLE referee (
    id						INT			PRIMARY KEY,
	nationalID_or_passport	VARCHAR(15)	UNIQUE NOT NULL REFERENCES human(nationalID_or_passport),
	federation_card_date	DATE,
	level 					CHAR(1)		NOT NULL 
		CHECK(level IN ('A', 'B', 'C', 'D')) -- something like this for level (question doesn't give us more information).
);


CREATE TABLE referee_committee (
    season_id		INT		NOT NULL REFERENCES season(id) ON DELETE CASCADE,
    referee_id		INT		NOT NULL REFERENCES referee(id),
    PRIMARY KEY(season_id, referee_id)
);


-- At the end we have trigger for checking the uniqueness of referees in a match.
CREATE TABLE match_referee_team (
    game_id					INT NOT NULL REFERENCES game(id) ON DELETE CASCADE,
    main_referee_id			INT NOT NULL REFERENCES referee(id),
	rating_mr       		SMALLINT CHECK (rating_mr BETWEEN 1 AND 10),
    assistant1_referee_id	INT NOT NULL REFERENCES referee(id),
	rating_asr1       		SMALLINT CHECK (rating_asr1 BETWEEN 1 AND 10),
	assistant2_referee_id	INT NOT NULL REFERENCES referee(id),
	rating_asr2       		SMALLINT CHECK (rating_asr2 BETWEEN 1 AND 10),
    fourth_referee_id		INT NOT NULL REFERENCES referee(id),
	rating_fr       		SMALLINT CHECK (rating_fr BETWEEN 1 AND 10),
	observer_referee_id		INT NOT NULL REFERENCES referee(id),
    rating_obr              SMALLINT CHECK (rating_obr BETWEEN 1 AND 10),
	game_description		TEXT,
	PRIMARY KEY (game_id)
);


CREATE TABLE transfer (
    player_id				INT 		NOT NULL REFERENCES player(id),
    team_id			        INT 		NOT NULL REFERENCES team(id),
	buy_or_sell				VARCHAR(15) NOT NULL CHECK (buy_or_sell IN ('bought from', 'sold to')),
	contracting_party_team	TEXT,
	team_country			TEXT,
	monthly_salary			INT			NOT NULL,
	data					DATE		NOT NULL,
	PRIMARY KEY (player_id, team_id, data)
);


-- trigger for checking the referees: The 5 referees in a game must be different

CREATE OR REPLACE FUNCTION check_unique_referees()
RETURNS TRIGGER AS $$
DECLARE
    refs INTEGER[] := ARRAY[
        NEW.main_referee_id,
        NEW.assistant1_referee_id,
        NEW.assistant2_referee_id,
        NEW.fourth_referee_id,
        NEW.observer_referee_id
    ];
    distinct_count INT;
BEGIN
    SELECT COUNT(DISTINCT r)
    INTO distinct_count
    FROM unnest(refs) AS r;

    IF array_length(refs, 1) != distinct_count THEN
        RAISE EXCEPTION 'Each referee must be unique for the match';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

 