import os
import random
import psycopg2
from psycopg2.extras import execute_values
from faker import Faker
from datetime import date, timedelta

fake = Faker()
Faker.seed(42)
random.seed(42)

# --------------- Defining some constants ---------------
SCALE_TEAMS = 200 
SCALE_STADIUMS = 50
SCALE_HUMANS = 5000
SCALE_PLAYERS = 4000
SCALE_GAMES = 10000
SCALE_TEAM_PER_SEASON = 22
SCALE_PLAYER_EACH_TEAM_GAME = 18

# --------------- Defining database connection ---------------
DBNAME = "football_leagues"
DBUSER = "postgres"
DBHOST = "localhost"
DBPORT = 5432
DBPASS = os.environ.get("POSTGRES_PASSWORD")

if not DBPASS:
    raise RuntimeError("Set POSTGRES_PASSWORD environment variable before running.")
conn = psycopg2.connect(dbname=DBNAME, user=DBUSER, password=DBPASS, host=DBHOST, port=DBPORT)
cur = conn.cursor()
print("Connected")

# Small helpers to do inserts with execute_values & data selection after insertion
def bulk_insert(cur, table, cols, rows):
    print(f"Inserting {len(rows)} rows into {table}...")    
    sql = f"INSERT INTO {table} ({', '.join(cols)}) VALUES %s"
    execute_values(cur, sql, rows)

def select_single_col(cur, table, col):
    cur.execute(f"SELECT {col} FROM {table} ORDER BY {col}")
    return [row[0] for row in cur.fetchall()]

# ------------- Clear all tables => every run is reproducible -------------
print("Truncating tables & resetting identities...")
cur.execute("""
    TRUNCATE TABLE 
        match_referee_team,
        match_event_players,
        match_event_staff,
        team_game_player_list,
        staff_assignment,
        team_game_stats,
        team_game,
        player_team,
        transfer,
        referee_committee,
        referee,
        staff,
        player,
        human,
        stadium,
        game,
        weekk,
        season_team,
        season,
        team,
        league
    RESTART IDENTITY CASCADE;
""")
conn.commit()

# ---------- 1) Leagues (small fixed set) ----------
leagues = [
    ('Persian Gulf Pro League',),
    ('Azadegan League',),
    ('Hazfi Cup',),
    ('Champions League',),
    ('Europa League',)
]
bulk_insert(cur, 'league', ['name'], leagues)
league_names = [league[0] for league in leagues] 

# ---------- 2) Seasons (2 per league) ----------
seasons = []
for ln in league_names:
    seasons.append((ln, '2023-2024'))
    seasons.append((ln, '2024-2025'))
bulk_insert(cur, 'season', ['league_name', 'name'], seasons)
season_ids = select_single_col(cur, 'season', 'id')

# ---------- 3) Teams ----------
teams = []
for i in range(SCALE_TEAMS):
    name = f"{fake.company()} FC"
    founded = fake.date_between(start_date='-100y', end_date='-10y')
    city = fake.city()
    teams.append((name, founded, city))
bulk_insert(cur, 'team', ['name','founded_date','city'], teams)
team_ids = select_single_col(cur, 'team', 'id')

# ---------- 4) 8 Weeks per season ----------
weeks = []
for sid in season_ids:
    base = date(2023, 8, 1) + timedelta(days=(sid % 30))  # vary a bit
    for w in range(1, 9):
        start = base + timedelta(days=(w-1)*7)
        end = start + timedelta(days=6)
        dr = f'[{start.isoformat()},{end.isoformat()}]'
        weeks.append((w, sid, dr))
bulk_insert(cur, 'weekk', ['week_number','season_id','data'], weeks)
cur.execute("SELECT * FROM weekk")
week_rows = cur.fetchall()

# ---------- 5) Humans ----------
name_map = {
    "Mohammad" : "محمد",
    "John" : "جان",
    "Frank" : "فرانک",
} # We need something like this for first names and last names.

humans = []
for i in range(SCALE_HUMANS):
    if i % 20 == 0:  # some passport-like strings occasionally
        nid = fake.bothify(text='??##??######').upper()
    else:
        nid = f"{1000000000 + i}"  # unique 10-digit
    fn_en = fake.first_name()
    ln_en = fake.last_name()
    fn_fa = name_map.get(fn_en, fn_en)  # fallback: keep English if no mappin
    ln_fa = name_map.get(ln_en, ln_en)
    bdate = fake.date_between(start_date='-50y', end_date='-18y')
    addr = fake.address().replace("\n", ", ")
    nat = fake.country()
    humans.append((nid, fn_fa, ln_fa, fn_en, ln_en, bdate, addr, nat))
bulk_insert(cur, 'human', ['nationalID_or_passport','first_name_fa','last_name_fa','first_name_en','last_name_en','birth_date','home_address','nationality'], humans)
human_ids = [nid[0] for nid in humans] 

# ---------- 6) Players ----------
players = []
for pid in range(1, SCALE_PLAYERS + 1):
    national = human_ids[pid-1]
    fed_date = fake.date_between(start_date='-10y', end_date='today')
    current_team = random.choice(team_ids)
    players.append((pid, national, fed_date, current_team))
bulk_insert(cur, 'player', ['id','nationalID_or_passport','federation_card_date','current_team_id'], players)

# ---------- 7) Stadiums ----------
stadiums = []
for i in range(SCALE_STADIUMS):
    city = fake.unique.city()
    name = f"{city} Stadium"
    addr = fake.address().replace("\n", ", ") # Replaces \n with , to make it one line (some Faker addresses are multi-line).
    capacity = random.randint(5000, 80000)
    facilities = ", ".join(random.sample(["Parking", "Shop", "Restaurant", "WiFi", "Hotel Nearby"], random.randint(1, 3))) # 1–3 random facilities
    level = random.choice(['A','B','C'])
    ticket_price = random.randint(10, 100)
    approved = random.choice([True, True, False])
    stadiums.append((name, city, addr, capacity, facilities, level, ticket_price, approved))
bulk_insert(cur, 'stadium', ['name','city','address','capacity','facilities','level','ticket_price','approved_federation'], stadiums)
stadium_names = [sn[0] for sn in stadiums] 

# ---------- 8) Games ----------
games = []
for gid in range(SCALE_GAMES):
    week_no, season_id, week_date_range = random.choice(week_rows)
    home = random.choice(team_ids)
    away = random.choice(team_ids)
    while away == home:
        away = random.choice(team_ids)
    stadium = random.choice(stadium_names)
    
    start_date = week_date_range.lower  # start of range
    end_date = week_date_range.upper  # end of range
    # Pick a random day between start and end (inclusive)
    delta_days = (end_date - start_date).days
    game_date = start_date + timedelta(days=random.randint(0, delta_days))

    game_time = f"{random.randint(12, 22):02d}:{random.choice([0,15,30,45]):02d}:00" # like "20:45:00"
    # result: keep NULL for games or random result
    if random.random() < 0.5:
        result = None
    else:
        result = f"{random.randint(0,5)}-{random.randint(0,5)}"
    games.append((week_no, season_id, home, away, stadium, game_date, game_time, result))
bulk_insert(cur, 'game', ['week_number','season_id','home_team_id','away_team_id','stadium_name','date','time','result'], games)
game_ids = select_single_col(cur, 'game', 'id')

# ---------- 9) player_team ----------
player_team_rows = []
for pid in range(1, SCALE_PLAYERS+1):
    # number of assignments per player
    n_assign = random.randint(1, 4)
    used_combinations = set()  # Track unique combinations for this player
    for _ in range(n_assign):
        while True: # Keep trying until we get a unique combination
            team = random.choice(team_ids)
            season = random.choice(season_ids)
            combination = (pid, team, season)
            if combination not in used_combinations:
                used_combinations.add(combination)
                salary = random.randint(20000, 1000000)
                player_team_rows.append((pid, team, season, salary, None))
                break
bulk_insert(cur, 'player_team', ['player_id','team_id','season_id','monthly_salary','terminated_date'], player_team_rows)

# ------------ 10) season_team ------------
season_team_rows = []
for season in season_ids:
    teams_in_season = random.sample(team_ids, SCALE_TEAM_PER_SEASON)
    scores = {team: random.randint(15, 110) for team in teams_in_season}
    # Sort teams by score and assign ranks
    sorted_teams = sorted(teams_in_season, key=lambda t: scores[t], reverse=True)
    for rank, team in enumerate(sorted_teams, start=1):
        season_team_rows.append((season, team, scores[team], rank))
bulk_insert(cur, 'season_team', ['season_id', 'team_id', 'team_score', 'rank'], season_team_rows)

# ------------ 11) staff ------------
n_staff = max(200, SCALE_TEAMS // 2)
staff_rows = []
for sid in range(1, n_staff+1):
    nat = human_ids[(SCALE_PLAYERS + sid) % len(human_ids)]
    fed = fake.date_between(start_date='-15y', end_date='today')
    role = random.choice(['head_coach', 'coach', 'doctor', 'team_supervisor'])
    ct = random.choice(team_ids)
    staff_rows.append((sid, nat, fed, role, ct))
bulk_insert(cur, 'staff', ['id','nationalID_or_passport','federation_card_date','role','current_team_id'], staff_rows)
staff_ids = [t[0] for t in staff_rows]

# ---------- 12) Team_game (two rows per game: home team and away team) ----------
team_games = []
for gid in game_ids:
    cur.execute(f"SELECT home_team_id, away_team_id FROM game WHERE id = {gid}")
    home, away = cur.fetchone()
    home_score = random.choice([0,1,3])
    away_score = 1 if home_score == 1 else 3 - home_score
    team_games.append((home, gid, home_score))
    team_games.append((away, gid, away_score))
bulk_insert(cur, 'team_game', ['team_id','game_id','team_point'], team_games)

cur.execute("SELECT id, team_id, game_id FROM team_game ORDER BY id")
team_game_ids = [r[0] for r in cur.fetchall()]

# ---------- 13) team_game_player_list ----------
tgp_rows = []
player_ids = list(range(1, SCALE_PLAYERS+1))
for tg_id in random.sample(team_game_ids, min(SCALE_GAMES, 1000)):
    selected_players = random.sample(player_ids, SCALE_PLAYER_EACH_TEAM_GAME) 
    for idx, pid in enumerate(selected_players):
        role = 'starter' if idx < 11 else 'sub'
        tgp_rows.append((tg_id, pid, role))
bulk_insert(cur, 'team_game_player_list', ['team_game_id','player_id','role'], tgp_rows)

# ---------- 14) staff_assignment ----------
staff_assignment_rows = []
for tg_id in random.sample(team_game_ids, min(SCALE_GAMES, 1000)):
    selected_staff = random.sample(staff_ids, random.randint(3,5))
    for staff_id in selected_staff:
        staff_assignment_rows.append((tg_id, staff_id, random.choice(['head_coach','coach','doctor','team_supervisor'])))
bulk_insert(cur, 'staff_assignment', ['team_game_id','staff_id','role'], staff_assignment_rows)

# ---------- 15, 16) match_event_players & match_event_staff ----------
mep_rows = []
mes_rows = []
for tg_id in random.sample(team_game_ids, min(len(team_game_ids), 2000)):
    for _ in range(random.randint(1, 4)):
        pid = random.choice(player_ids)
        et = random.choice(['normal_goal','foul','yellow_card','penalty_goal','substitute_in','substitute_out'])
        minutes = random.randint(0, 95) 
        tm = f"{minutes//60:02d}:{minutes%60:02d}:{random.randint(0, 59):02d}"
        mep_rows.append((pid, tg_id, et, tm))
    # staff events
    for _ in range(random.randint(0,2)):
        sid = random.choice(staff_ids)
        et = random.choice(['direct_red_card','yellow_card','second_yellow_card_(red_card)'])
        minutes = random.randint(0, 95) 
        tm = f"{minutes//60:02d}:{minutes%60:02d}:{random.randint(0, 59):02d}"
        mes_rows.append((sid, tg_id, et, tm))
bulk_insert(cur, 'match_event_players', ['player_id','team_game_id','event_type','time'], mep_rows)
bulk_insert(cur, 'match_event_staff', ['staff_id','team_game_id','event_type','time'], mes_rows)

# ---------- 17) team_game_stats ----------
tgs_rows = []
for tg_id in team_game_ids:
    possession = random.randint(30,70)
    passes = random.randint(100,800)
    succ = int(passes * random.uniform(0.6, 0.9))
    big = random.randint(0,10)
    corners = random.randint(0,15)
    offsides = random.randint(0,5)
    shots = random.randint(5,30)
    tgs_rows.append((tg_id, possession, passes, succ, big, corners, offsides, shots))
bulk_insert(cur, 'team_game_stats', ['team_game_id','possession_pct','passes','successful_passes','big_chances','corners','offsides','shots'], tgs_rows)

# ---------- 18) Referees ----------
n_referees = min(100, SCALE_TEAMS // 2)
nationals = random.sample(human_ids, n_referees)
referees = []
for rid in range(n_referees):
    national = nationals[rid]
    fed_date = fake.date_between(start_date='-15y', end_date='today')
    level = random.choice(['A','B','C','D'])
    referees.append((rid, national, fed_date, level))
bulk_insert(cur, 'referee', ['id','nationalID_or_passport','federation_card_date','level'], referees)
referee_ids = [r[0] for r in referees]

# ---------- 19) referee_committee ----------
rc_rows = []
for sid in season_ids:
    referrees = random.sample(referee_ids, min(10, len(referees)))
    for rid in referrees:
        rc_rows.append((sid, rid))
bulk_insert(cur, 'referee_committee', ['season_id','referee_id'], rc_rows)

# ---------- 20) match_referee_team ----------
descriptions = [
    "A thrilling match with lots of action.",
    "A tense game decided in the final minutes.",
    "Both teams showed great defense.",
    "A high-scoring affair with many goals.",
    "An intense rivalry game full of drama.",
    "Fans witnessed a stunning upset today."
] # Something like this is good for random description :)
mrt_rows = []
for gid in game_ids:
    refs = random.sample(referee_ids, 5) # pick 5 distinct referees
    ratings = [random.randint(5,10) for _ in range(5)]
    desc = random.choice(descriptions)
    mrt_rows.append((gid, refs[0], ratings[0], refs[1], ratings[1], refs[2], ratings[2], refs[3], ratings[3], refs[4], ratings[4], desc))
bulk_insert(cur, 'match_referee_team', ['game_id','main_referee_id','rating_mr','assistant1_referee_id','rating_asr1',
    'assistant2_referee_id','rating_asr2','fourth_referee_id','rating_fr','observer_referee_id', 'rating_obr','game_description'], mrt_rows)

# ---------- 21) transfers ----------
transfer_rows = []
for pid in random.sample(player_ids, min(1000, len(player_ids))):
    team = random.choice(team_ids)
    buy_sell = random.choice(['bought from','sold to'])
    cp = f"{fake.company()} FC"
    country = fake.country()
    salary = random.randint(20000, 1000000)
    dt = fake.date_between(start_date='-2y', end_date='today')
    transfer_rows.append((pid, team, buy_sell, cp, country, salary, dt))
bulk_insert(cur, 'transfer', ['player_id','team_id','buy_or_sell','contracting_party_team','team_country','monthly_salary','data'], transfer_rows)

# ---------- Final commit and analyze ----------
conn.commit()
print("All data inserted. Running ANALYZE...\n")
cur.execute("ANALYZE;")
conn.commit()

print("Done. Summary counts:")
tables = (
    ['league','season','team','weekk','human','player','stadium','game',
    'player_team', 'season_team', 'staff', 'team_game','team_game_player_list',
    'staff_assignment', 'match_event_players','match_event_staff','team_game_stats',
    'referee','referee_committee','match_referee_team','transfer']
)
for i in range(len(tables)):
    t = tables[i]
    cur.execute(f"SELECT count(*) FROM {t}")
    print(f"{i+1}) {t}: {cur.fetchone()[0]}")

cur.close()
conn.close()
print("Connection closed.")
