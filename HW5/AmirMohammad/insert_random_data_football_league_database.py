import psycopg2
import os

# Get the password from the environment variable for security
password = os.environ.get("POSTGRES_PASSWORD")

# Connection to football_leagues database
try:
    connection = psycopg2.connect (
        dbname="football_leagues",
        user="postgres",
        password=password,
        host="localhost",
        port="5432"
    )
    print("Connected to the database")
except Exception as e:
    print("Connection failed:", e)
    exit()

cur = connection.cursor()

# Clear all tables before inserting
cur.execute("""
    TRUNCATE TABLE 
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
        match_event_staff,
        match_event_players,
        match_referee_team,
        transfer,
        referee,
        referee_committee,
        staff_assignment,
        team_game_stats
    RESTART IDENTITY CASCADE;
""")
connection.commit()
print("All tables cleared and IDs reset.\n\n")


# 1) League
leagues = [
    ('Persian Gulf Pro League',),
    ('Azadegan League',),
    ('Hazfi Cup',),
    ('Champions League',),
    ('Europa League',)
]
cur.executemany("INSERT INTO league (name) VALUES (%s);", leagues)

# 2) Season
seasons = [
    ('Persian Gulf Pro League', '1402-1403'),
    ('Persian Gulf Pro League', '1403-1404'),
    ('Azadegan League', '1402-1403'),
    ('Azadegan League', '1403-1404'),
    ('Hazfi Cup', '1402-1403'),
    ('Hazfi Cup', '1403-1404')
]
cur.executemany("INSERT INTO season (league_name, name) VALUES (%s, %s);", seasons)

# Get actual season IDs after insertion
cur.execute("SELECT id, league_name, name FROM season ORDER BY id")
season_ids = cur.fetchall()


# 3) Team
teams = [
    ('Persepolis', '1963-12-01', 'Tehran'),
    ('Esteghlal', '1945-09-24', 'Tehran'),
    ('Sepahan', '1953-07-15', 'Isfahan'),
    ('Tractor', '1970-03-01', 'Tabriz'),
    ('Foolad', '1986-06-01', 'Ahvaz'),
    ('Naft Tehran', '1950-01-01', 'Tehran'),
    ('Paykan', '1967-01-01', 'Qazvin'),
    ('Gol Gohar', '1972-01-01', 'Sirjan'),
    ('Aluminium Arak', '1971-01-01', 'Arak'),
    ('Mes Rafsanjan', '1989-01-01', 'Rafsanjan'),
    ('Sanat Naft', '1972-01-01', 'Abadan'),
    ('Zob Ahan', '1969-01-01', 'Isfahan'),
    ('Shahin Bushehr', '1942-01-01', 'Bushehr'),
    ('Malavan', '1968-01-01', 'Anzali'),
    ('Saba Qom', '2002-01-01', 'Qom'),
    ('Rah Ahan', '1937-01-01', 'Tehran'),
    ('PAS Tehran', '1963-01-01', 'Tehran'),
    ('Damash Gilan', '2008-01-01', 'Rasht'),
    ('Siah Jamegan', '1997-01-01', 'Mashhad'),
    ('Nassaji Mazandaran', '1959-01-01', 'Qaem Shahr')  
]
cur.executemany("INSERT INTO team (name, founded_date, city) VALUES (%s, %s, %s);", teams)

# 4) Week - using actual season IDs
weeks = []
for season_id, league_name, season_name in season_ids:
    if league_name == 'Persian Gulf Pro League' and season_name == '1402-1403':
        weeks.extend([
            (1, season_id, '[2023-08-01,2023-08-07]'),
            (2, season_id, '[2023-08-08,2023-08-14]'),
            (3, season_id, '[2023-08-15,2023-08-21]'),
            (4, season_id, '[2023-08-22,2023-08-28]'),
            (5, season_id, '[2023-08-29,2023-09-04]')
        ])
    elif league_name == 'Persian Gulf Pro League' and season_name == '1403-1404':
        weeks.extend([
            (1, season_id, '[2024-08-01,2024-08-07]'),
            (2, season_id, '[2024-08-08,2024-08-14]'),
            (3, season_id, '[2024-08-15,2024-08-21]')
        ])
    elif league_name == 'Azadegan League' and season_name == '1402-1403':
        weeks.extend([
            (1, season_id, '[2023-08-01,2023-08-07]'),
            (2, season_id, '[2023-08-08,2023-08-14]')
        ])
    elif league_name == 'Azadegan League' and season_name == '1403-1404':
        weeks.extend([
            (1, season_id, '[2024-08-01,2024-08-07]'),
            (2, season_id, '[2024-08-08,2024-08-14]')
        ])
    elif league_name == 'Hazfi Cup' and season_name == '1402-1403':
        weeks.extend([
            (1, season_id, '[2023-09-01,2023-09-07]'),
            (2, season_id, '[2023-09-08,2023-09-14]')
        ])
    elif league_name == 'Hazfi Cup' and season_name == '1403-1404':
        weeks.extend([
            (1, season_id, '[2024-09-01,2024-09-07]'),
            (2, season_id, '[2024-09-08,2024-09-14]')
        ])

cur.executemany("INSERT INTO weekk (week_number, season_id, data) VALUES (%s, %s, %s);", weeks)

# 5) Human
humans = [
    ('1234567890', 'Ali', 'Ahmadi', 'Ali', 'Ahmadi', '1990-05-15', 'Tehran, Valiasr Street', 'Iranian'),
    ('2345678901', 'Mohammad', 'Rezaei', 'Mohammad', 'Rezaei', '1988-12-03', 'Isfahan, Chaharbagh Street', 'Iranian'),
    ('3456789012', 'Hassan', 'Mohammadi', 'Hassan', 'Mohammadi', '1992-08-20', 'Tabriz, Imam Street', 'Iranian'),
    ('4567890123', 'Reza', 'Karimi', 'Reza', 'Karimi', '1985-03-10', 'Ahvaz, Azadi Street', 'Iranian'),
    ('5678901234', 'Amir', 'Hosseini', 'Amir', 'Hosseini', '1995-11-25', 'Qom, Imam Street', 'Iranian'),
    ('6789012345', 'Saeed', 'Jafari', 'Saeed', 'Jafari', '1987-07-18', 'Shiraz, Zand Street', 'Iranian'),
    ('7890123456', 'Mehdi', 'Nouri', 'Mehdi', 'Nouri', '1993-04-12', 'Mashhad, Imam Reza Street', 'Iranian'),
    ('8901234567', 'Javad', 'Sadeghi', 'Javad', 'Sadeghi', '1989-09-30', 'Karaj, Gohardasht Street', 'Iranian'),
    ('9012345678', 'Ali', 'Mahmoudi', 'Ali', 'Mahmoudi', '1991-06-22', 'Yazd, Imam Street', 'Iranian'),
    ('0123456789', 'Hossein', 'Alizadeh', 'Hossein', 'Alizadeh', '1986-01-14', 'Urmia, Imam Street', 'Iranian'),
    ('1111111111', 'Ahmad', 'Bahrami', 'Ahmad', 'Bahrami', '1994-02-28', 'Kermanshah, Modarres Street', 'Iranian'),
    ('2222222222', 'Mahmoud', 'Farhadi', 'Mahmoud', 'Farhadi', '1984-10-05', 'Sanandaj, Imam Street', 'Iranian'),
    ('3333333333', 'Ali', 'Kazemi', 'Ali', 'Kazemi', '1996-12-08', 'Zanjan, Imam Street', 'Iranian'),
    ('4444444444', 'Reza', 'Mahdavi', 'Reza', 'Mahdavi', '1983-07-16', 'Arak, Imam Street', 'Iranian'),
    ('5555555555', 'Mohammad', 'Najafi', 'Mohammad', 'Najafi', '1997-03-25', 'Qazvin, Imam Street', 'Iranian'),
    ('6666666666', 'Hassan', 'Razavi', 'Hassan', 'Razavi', '1982-11-11', 'Bushehr, Imam Street', 'Iranian'),
    ('7777777777', 'Amir', 'Sharifi', 'Amir', 'Sharifi', '1998-08-19', 'Anzali, Imam Street', 'Iranian'),
    ('8888888888', 'Saeed', 'Taheri', 'Saeed', 'Taheri', '1981-05-03', 'Qaem Shahr, Imam Street', 'Iranian'),
    ('9999999999', 'Mehdi', 'Yazdi', 'Mehdi', 'Yazdi', '1999-01-07', 'Mashhad, Imam Reza Street', 'Iranian'),
    ('0000000000', 'Javad', 'Esfahani', 'Javad', 'Esfahani', '1980-12-15', 'Isfahan, Chaharbagh Street', 'Iranian'),
    ('ABCD123456', 'John', 'Smith', 'John', 'Smith', '1990-06-10', 'London, UK', 'British'),
    ('EFGH789012', 'Carlos', 'Rodriguez', 'Carlos', 'Rodriguez', '1988-09-22', 'Madrid, Spain', 'Spanish'),
    ('IJKL345678', 'Pierre', 'Dubois', 'Pierre', 'Dubois', '1992-03-18', 'Paris, France', 'French'),
    ('MNOP901234', 'Hans', 'Mueller', 'Hans', 'Mueller', '1985-11-30', 'Berlin, Germany', 'German'),
    ('QRST567890', 'Marco', 'Russo', 'Marco', 'Russo', '1993-07-14', 'Rome, Italy', 'Italian')
]
cur.executemany("INSERT INTO human (nationalID_or_passport, first_name_fa, last_name_fa, first_name_en, last_name_en, birth_date, home_address, nationality) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);", humans)

cur.execute("SELECT id FROM team ORDER BY id")
team_ids = cur.fetchall()

# 6) Player
players = [
    (1, '1234567890', '2010-01-15', team_ids[0][0]),
    (2, '2345678901', '2008-03-20', team_ids[1][0]),
    (3, '3456789012', '2012-06-10', team_ids[2][0]),
    (4, '4567890123', '2005-09-05', team_ids[3][0]),
    (5, '5678901234', '2015-02-28', team_ids[4][0]),
    (6, '6789012345', '2007-11-12', team_ids[5][0]),
    (7, '7890123456', '2013-04-18', team_ids[6][0]),
    (8, '8901234567', '2009-08-25', team_ids[7][0]),
    (9, '9012345678', '2011-12-03', team_ids[8][0]),
    (10, '0123456789', '2006-05-15', team_ids[9][0]),
    (11, '1111111111', '2014-07-22', team_ids[10][0]),
    (12, '2222222222', '2004-10-08', team_ids[11][0]),
    (13, '3333333333', '2016-01-30', team_ids[12][0]),
    (14, '4444444444', '2003-12-14', team_ids[13][0]),  
    (15, '5555555555', '2017-03-07', team_ids[14][0]),
    (16, '6666666666', '2002-06-21', team_ids[15][0]),
    (17, '7777777777', '2018-05-12', team_ids[16][0]),
    (18, '8888888888', '2001-09-28', team_ids[17][0]),
    (19, '9999999999', '2019-08-15', team_ids[18][0]),
    (20, '0000000000', '2000-04-03', team_ids[19][0])
]
cur.executemany("INSERT INTO player (id, nationalID_or_passport, federation_card_date, current_team_id) VALUES (%s, %s, %s, %s);", players)

# 7) Stadium
stadiums = [
    ('Azadi', 'Tehran', 'Tehran, Azadi Highway', 78116, 'Parking, Restaurant, Shop', 'A', 50000, True),
    ('Imam Reza', 'Mashhad', 'Mashhad, Imam Reza Street', 35000, 'Parking, Restaurant', 'A', 40000, True),
    ('Fooladshahr', 'Isfahan', 'Isfahan, Fooladshahr', 30000, 'Parking, Restaurant', 'B', 35000, True),
    ('Yadegar Imam', 'Tabriz', 'Tabriz, Imam Street', 25000, 'Parking', 'B', 30000, True),
    ('Takhti', 'Ahvaz', 'Ahvaz, Azadi Street', 20000, 'Parking, Restaurant', 'C', 25000, True),
    ('Shahid Dastgerdi', 'Qom', 'Qom, Imam Street', 15000, 'Parking', 'C', 20000, True),
    ('Shahid Shirudi', 'Shiraz', 'Shiraz, Zand Street', 18000, 'Parking, Restaurant', 'C', 22000, True),
    ('Imam Ali', 'Mashhad', 'Mashhad, Imam Reza Street', 12000, 'Parking', 'C', 18000, True),
    ('Shahid Kazemi', 'Karaj', 'Karaj, Gohardasht Street', 10000, 'Parking', 'C', 15000, True),
    ('Shahid Beheshti', 'Yazd', 'Yazd, Imam Street', 8000, 'Parking', 'C', 12000, True)
]
cur.executemany("INSERT INTO stadium (name, city, address, capacity, facilities, level, ticket_price, approved_federation) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);", stadiums)

# 8) Game - using actual season IDs
games = []
for season_id, league_name, season_name in season_ids:
    if league_name == 'Persian Gulf Pro League' and season_name == '1402-1403':
        games.extend([
            (1, season_id, team_ids[0][0], team_ids[1][0], 'Azadi', '2023-08-05', '20:30:00', '2-1'),
            (1, season_id, team_ids[1][0], team_ids[2][0], 'Fooladshahr', '2023-08-06', '19:00:00', '1-1'),
            (2, season_id, team_ids[0][0], team_ids[2][0], 'Azadi', '2023-08-12', '20:30:00', '0-2'),
            (2, season_id, team_ids[2][0], team_ids[3][0], 'Yadegar Imam', '2023-08-13', '19:00:00', '1-0'),
            (3, season_id, team_ids[3][0], team_ids[4][0], 'Takhti', '2023-08-19', '20:30:00', '0-3'),
            (3, season_id, team_ids[4][0], team_ids[5][0], 'Shahid Dastgerdi', '2023-08-20', '19:00:00', '2-2')
        ])
    elif league_name == 'Persian Gulf Pro League' and season_name == '1403-1404':
        games.extend([
            (1, season_id, team_ids[0][0], team_ids[1][0], 'Azadi', '2024-08-03', '20:30:00', '1-1'),
            (1, season_id, team_ids[1][0], team_ids[2][0], 'Azadi', '2024-08-04', '19:00:00', '3-0'),
            (2, season_id, team_ids[2][0], team_ids[3][0], 'Fooladshahr', '2024-08-10', '20:30:00', '2-1'),
            (2, season_id, team_ids[3][0], team_ids[4][0], 'Yadegar Imam', '2024-08-11', '19:00:00', '0-0')
        ])

cur.executemany("INSERT INTO game (week_number, season_id, home_team_id, away_team_id, stadium_name, date, time, result) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);", games)

# Get actual game IDs after insertion
cur.execute("SELECT id FROM game ORDER BY id")
game_ids = [row[0] for row in cur.fetchall()]

# 9) Player_team - using actual season IDs
player_teams = []
for season_id, league_name, season_name in season_ids:
    if league_name == 'Persian Gulf Pro League' and season_name == '1402-1403':
        player_teams.extend([
            (1, team_ids[0][0], season_id, 50000000, None),
            (2, team_ids[1][0], season_id, 45000000, None),
            (3, team_ids[2][0], season_id, 48000000, None),
            (4, team_ids[3][0], season_id, 42000000, None),
            (5, team_ids[4][0], season_id, 52000000, None),
            (6, team_ids[5][0], season_id, 46000000, None),
            (7, team_ids[6][0], season_id, 44000000, None),
            (8, team_ids[7][0], season_id, 40000000, None),
            (9, team_ids[8][0], season_id, 50000000, None),
            (10, team_ids[9][0], season_id, 45000000, None)
        ])
    elif league_name == 'Persian Gulf Pro League' and season_name == '1403-1404':
        player_teams.extend([
            (1, team_ids[0][0], season_id, 55000000, None),
            (2, team_ids[1][0], season_id, 50000000, None),
            (3, team_ids[2][0], season_id, 53000000, None),
            (4, team_ids[3][0], season_id, 47000000, None),
            (5, team_ids[4][0], season_id, 57000000, None)
        ])

cur.executemany("INSERT INTO player_team (player_id, team_id, season_id, monthly_salary, terminated_date) VALUES (%s, %s, %s, %s, %s);", player_teams)

# 10) Season_team - using actual season IDs
season_teams = []
for season_id, league_name, season_name in season_ids:
    if league_name == 'Persian Gulf Pro League' and season_name == '1402-1403':
        season_teams.extend([
            (season_id, team_ids[0][0], 45, 1),
            (season_id, team_ids[1][0], 42, 2),
            (season_id, team_ids[2][0], 38, 3),
            (season_id, team_ids[3][0], 35, 4),
            (season_id, team_ids[4][0], 32, 5),
            (season_id, team_ids[5][0], 29, 6),
            (season_id, team_ids[6][0], 26, 7),
            (season_id, team_ids[7][0], 23, 8)
        ])
    elif league_name == 'Persian Gulf Pro League' and season_name == '1403-1404':
        season_teams.extend([
            (season_id, team_ids[0][0], 48, 1),
            (season_id, team_ids[1][0], 44, 2),
            (season_id, team_ids[2][0], 40, 3),
            (season_id, team_ids[3][0], 37, 4),
            (season_id, team_ids[4][0], 34, 5),
            (season_id, team_ids[5][0], 31, 6),
            (season_id, team_ids[6][0], 28, 7),
            (season_id, team_ids[7][0], 25, 8)
        ])

cur.executemany("INSERT INTO season_team (season_id, team_id, team_score, rank) VALUES (%s, %s, %s, %s);", season_teams)

# 11) Staff
staff = [
    (1, 'ABCD123456', '2015-01-10', 'head_coach', team_ids[0][0]),
    (2, 'EFGH789012', '2014-03-15', 'coach', team_ids[0][0]),
    (3, 'IJKL345678', '2016-06-20', 'doctor', team_ids[1][0]),
    (4, 'MNOP901234', '2013-09-05', 'team_supervisor', team_ids[1][0]),
    (5, 'QRST567890', '2017-02-28', 'head_coach', team_ids[1][0]),
    (6, 'ABCD123456', '2015-01-10', 'coach', team_ids[2][0]),
    (7, 'EFGH789012', '2014-03-15', 'doctor', team_ids[3][0]),
    (8, 'IJKL345678', '2016-06-20', 'team_supervisor', team_ids[3][0]),
    (9, 'MNOP901234', '2013-09-05', 'head_coach', team_ids[3][0]),
    (10, 'QRST567890', '2017-02-28', 'coach', team_ids[3][0])
]
cur.executemany("INSERT INTO staff (id, nationalID_or_passport, federation_card_date, role, current_team_id) VALUES (%s, %s, %s, %s, %s);", staff)

# 12) Team_game - using actual game IDs
team_games = []
for i, game_id in enumerate(game_ids):
    if i < len(game_ids) // 2:  # First half of games
        team_games.extend([
            (team_ids[0][0], game_id, 3),
            (team_ids[1][0], game_id, 0)
        ])
    else:  # Second half of games
        team_games.extend([
            (team_ids[2][0], game_id, 1),
            (team_ids[3][0], game_id, 1)
        ])

cur.executemany("INSERT INTO team_game (team_id, game_id, team_point) VALUES (%s, %s, %s);", team_games)

# Get actual team_game IDs after insertion
cur.execute("SELECT id FROM team_game ORDER BY id")
team_game_ids = [row[0] for row in cur.fetchall()]

# 13) Team_game_player_list - using actual team_game IDs
team_game_player_lists = []
for i, team_game_id in enumerate(team_game_ids):
    if i < len(team_game_ids):
        team_game_player_lists.extend([
            (team_game_id, 1, 'starter'),
            (team_game_id, 2, 'sub')
        ])

cur.executemany("INSERT INTO team_game_player_list (team_game_id, player_id, role) VALUES (%s, %s, %s);", team_game_player_lists)

# 14) Staff_assignment - using actual team_game IDs
staff_assignments = []
for i, team_game_id in enumerate(team_game_ids):
    if i < len(team_game_ids):
        staff_assignments.extend([
            (team_game_id, 1, 'head_coach'),
            (team_game_id, 2, 'coach')
        ])

cur.executemany("INSERT INTO staff_assignment (team_game_id, staff_id, role) VALUES (%s, %s, %s);", staff_assignments)

# 15) Match_event_players - using actual team_game IDs
match_event_players = []
for i, team_game_id in enumerate(team_game_ids[:5]):  # Use first 5 team_games
    match_event_players.extend([
        (1, team_game_id, 'normal_goal', '00:15:30'),
        (2, team_game_id, 'yellow_card', '00:25:15')
    ])

cur.executemany("INSERT INTO match_event_players (player_id, team_game_id, event_type, time) VALUES (%s, %s, %s, %s);", match_event_players)

# 16) Match_event_staff - using actual team_game IDs
match_event_staff = []
for i, team_game_id in enumerate(team_game_ids[:5]):  # Use first 5 team_games
    match_event_staff.extend([
        (1, team_game_id, 'yellow_card', '00:30:15'),
        (2, team_game_id, 'yellow_card', '00:45:30')
    ])

cur.executemany("INSERT INTO match_event_staff (staff_id, team_game_id, event_type, time) VALUES (%s, %s, %s, %s);", match_event_staff)

# 17) Team_game_stats - using actual team_game IDs
team_game_stats = []
for i, team_game_id in enumerate(team_game_ids):
    team_game_stats.append((team_game_id, 65, 450, 380, 8, 7, 3, 15))

cur.executemany("INSERT INTO team_game_stats (team_game_id, possession_pct, passes, successful_passes, big_chances, corners, offsides, shots) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);", team_game_stats)

# 18) Referee
referees = [
    (1, 'ABCD123456', '2010-01-15', 'A'),
    (2, 'EFGH789012', '2012-03-20', 'A'),
    (3, 'IJKL345678', '2014-06-10', 'B'),
    (4, 'MNOP901234', '2016-09-05', 'B'),
    (5, 'QRST567890', '2018-02-28', 'C'),
    (6, '1234567890', '2011-07-22', 'A'),
    (7, '2345678901', '2013-10-08', 'B'),
    (8, '3456789012', '2015-01-30', 'C'),
    (9, '4567890123', '2017-04-14', 'D'),
    (10, '5678901234', '2019-08-21', 'A')
]
cur.executemany("INSERT INTO referee (id, nationalID_or_passport, federation_card_date, level) VALUES (%s, %s, %s, %s);", referees)

# 19) Referee_committee - using actual season IDs
referee_committees = []
for season_id, league_name, season_name in season_ids:
    if league_name == 'Persian Gulf Pro League':
        referee_committees.extend([
            (season_id, 1),
            (season_id, 2),
            (season_id, 3),
            (season_id, 4),
            (season_id, 5)
        ])
    elif league_name == 'Azadegan League':
        referee_committees.extend([
            (season_id, 6),
            (season_id, 7),
            (season_id, 8)
        ])
    elif league_name == 'Hazfi Cup':
        referee_committees.extend([
            (season_id, 9),
            (season_id, 10)
        ])

cur.executemany("INSERT INTO referee_committee (season_id, referee_id) VALUES (%s, %s);", referee_committees)

# 20) Match_referee_team - using actual game IDs
match_referee_teams = []
for i, game_id in enumerate(game_ids):
    match_referee_teams.append((game_id, 1, 8, 2, 7, 3, 8, 4, 7, 5, 'Good game with fair refereeing'))

cur.executemany("INSERT INTO match_referee_team (game_id, main_referee_id, rating_mr, assistant1_referee_id, rating_asr1, assistant2_referee_id, rating_asr2, fourth_referee_id, rating_fr, observer_referee_id, game_description) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);", match_referee_teams)

# 21) Transfer
transfers = [
    (1, 1, 'bought from', 'Esteghlal', 'Iran', 50000000, '2023-06-15'),
    (2, 1, 'bought from', 'Sepahan', 'Iran', 45000000, '2023-07-20'),
    (3, 2, 'bought from', 'Persepolis', 'Iran', 48000000, '2023-08-10'),
    (4, 2, 'sold to', 'Tractor', 'Iran', 42000000, '2023-09-05'),
    (5, 3, 'bought from', 'Foolad', 'Iran', 52000000, '2023-06-25'),
    (6, 3, 'bought from', 'Naft Tehran', 'Iran', 46000000, '2023-07-15'),
    (7, 4, 'bought from', 'Paykan', 'Iran', 44000000, '2023-08-05'),
    (8, 4, 'sold to', 'Gol Gohar', 'Iran', 40000000, '2023-09-20'),
    (9, 5, 'bought from', 'Aluminium Arak', 'Iran', 50000000, '2023-06-30'),
    (10, 5, 'bought from', 'Mes Rafsanjan', 'Iran', 45000000, '2023-07-25'),
    (1, 1, 'bought from', 'Esteghlal', 'Iran', 55000000, '2024-06-15'),
    (2, 1, 'bought from', 'Sepahan', 'Iran', 50000000, '2024-07-20'),
    (3, 2, 'bought from', 'Persepolis', 'Iran', 53000000, '2024-08-10'),
    (4, 2, 'sold to', 'Tractor', 'Iran', 47000000, '2024-09-05'),
    (5, 3, 'bought from', 'Foolad', 'Iran', 57000000, '2024-06-25')
]
cur.executemany("INSERT INTO transfer (player_id, team_id, buy_or_sell, contracting_party_team, team_country, monthly_salary, data) VALUES (%s, %s, %s, %s, %s, %s, %s);", transfers)

# Commit all changes
connection.commit()
print("All data inserted successfully!")

# Close connection
cur.close()
connection.close()
print("\nDatabase connection closed.")


