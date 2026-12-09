-- schema of the central DB (multi_v3), exported from the live working copy
-- keep this file in step with the DB: any schema change goes here too

CREATE TABLE age_groups(id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE, max_age INTEGER, gender TEXT CHECK(gender IN('M','F')), name_ar TEXT NOT NULL, name_en TEXT, results_allowed INTEGER NOT NULL DEFAULT 1, team_level_only INTEGER NOT NULL DEFAULT 0);

CREATE TABLE api_tokens(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), token_hash TEXT NOT NULL, scope TEXT NOT NULL, expires_at TEXT);

CREATE TABLE area_alias(raw text primary key,canonical text not null,note text);

CREATE TABLE audit_log(id INTEGER PRIMARY KEY, at TEXT NOT NULL, user_id INTEGER REFERENCES users(id), action TEXT NOT NULL, table_name TEXT NOT NULL, row_id INTEGER, before_json TEXT, after_json TEXT, source TEXT);

CREATE TABLE box_match_meta(
  match_id INTEGER PRIMARY KEY REFERENCES matches(id),
  game_no INTEGER, sheet_competition TEXT, attendance INTEGER,
  duration TEXT, report_generated TEXT,
  crew_chief TEXT, umpires TEXT, venue_note TEXT,
  lead_changes INTEGER, times_tied INTEGER,
  source_note TEXT
);

CREATE TABLE box_scores(
  id INTEGER PRIMARY KEY,
  match_id INTEGER NOT NULL REFERENCES matches(id),
  team_id INTEGER NOT NULL REFERENCES teams(id),
  player_id INTEGER REFERENCES players(id),
  row_type TEXT NOT NULL CHECK(row_type IN ('player','team','totals')),
  sort_order INTEGER NOT NULL,
  jersey TEXT,
  name_ar TEXT,
  name_en TEXT,
  is_starter INTEGER NOT NULL DEFAULT 0,
  is_captain INTEGER NOT NULL DEFAULT 0,
  is_dnp INTEGER NOT NULL DEFAULT 0,
  minutes TEXT,
  fgm INTEGER, fga INTEGER, fg_pct REAL,
  p2m INTEGER, p2a INTEGER, p2_pct REAL,
  p3m INTEGER, p3a INTEGER, p3_pct REAL,
  ftm INTEGER, fta INTEGER, ft_pct REAL,
  orb INTEGER, drb INTEGER, trb INTEGER,
  ast INTEGER, tov INTEGER, st INTEGER, blk INTEGER,
  pf INTEGER, fd INTEGER, plus_minus INTEGER,
  eff INTEGER, pts INTEGER,
  UNIQUE(match_id, team_id, sort_order)
);

CREATE TABLE box_team_stats(
  match_id INTEGER NOT NULL REFERENCES matches(id),
  team_id INTEGER NOT NULL REFERENCES teams(id),
  q1 INTEGER, q2 INTEGER, q3 INTEGER, q4 INTEGER,
  pot INTEGER, pitp_pts INTEGER, pitp_m INTEGER, pitp_a INTEGER, pitp_pct REAL,
  scp INTEGER, fbp INTEGER, fbpt INTEGER, bench INTEGER,
  biggest_lead INTEGER, biggest_lead_score TEXT,
  biggest_run INTEGER, biggest_run_score TEXT,
  ppp REAL, time_with_lead TEXT,
  PRIMARY KEY(match_id, team_id)
);

CREATE TABLE club_venues(club_id integer not null, place_id integer not null, note text, name_en text, primary key(club_id,place_id));

CREATE TABLE clubs(id INTEGER PRIMARY KEY, name_ar TEXT NOT NULL, name_en TEXT, slug TEXT UNIQUE, region_id INTEGER REFERENCES regions(id), logo_url TEXT, website TEXT, club_code TEXT, governorate TEXT, city TEXT, district TEXT, address TEXT, lat REAL, lon REAL, club_type TEXT, has_basketball TEXT, verification_status TEXT, branch_code TEXT, official_name TEXT, entity_type TEXT, verification_source TEXT, last_verified TEXT, master_club_code TEXT, review_note TEXT);

CREATE TABLE coach_assignments(id integer primary key autoincrement,coach_id integer not null references coaches(id),club_id integer references clubs(id),club_text text,team_id integer references teams(id),role text,season_id integer references seasons(id),start_date text,end_date text,is_current integer,source_url text not null,source_kind text not null,fetched_at text not null,note text, tournament_id integer references tournaments(id));

CREATE TABLE coaches(id integer primary key autoincrement,name text not null,honorific text default 'كابتن',federation_code text,grade text,branch text,region_id integer references regions(id),gender_inferred text,profile_slug text,source_url text not null,source_kind text not null,source_page_modified text,fetched_at text not null,note text, highlight_me integer default 0, bio text, photo_url text);

CREATE TABLE extra_fixtures(id integer primary key,match_date text not null,match_time text,label text not null,side_a text not null,slug_a text,side_b text not null,slug_b text,venue_text text,source_note text);

CREATE TABLE fixtures_team_link(tournament_id integer not null,team_id integer not null,page_slug text not null,primary key(tournament_id,team_id));

CREATE TABLE group_carry_over(group_id INTEGER NOT NULL REFERENCES groups(id), source_stage_id INTEGER NOT NULL REFERENCES stages(id), PRIMARY KEY(group_id,source_stage_id));

CREATE TABLE group_points(group_id integer not null, team_id integer not null, rank integer not null, total_pts integer not null, source text, primary key(group_id,team_id));

CREATE TABLE group_teams(group_id INTEGER NOT NULL REFERENCES groups(id), team_id INTEGER NOT NULL REFERENCES teams(id), PRIMARY KEY(group_id,team_id));

CREATE TABLE groups(id INTEGER PRIMARY KEY, stage_id INTEGER NOT NULL REFERENCES stages(id), name_ar TEXT NOT NULL, ordinal INTEGER NOT NULL, is_official INTEGER NOT NULL DEFAULT 0);

CREATE TABLE import_batches(id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, source TEXT NOT NULL, source_commit TEXT);

CREATE TABLE imported_standings(id INTEGER PRIMARY KEY, tournament_id INTEGER NOT NULL REFERENCES tournaments(id), group_label TEXT, rank INTEGER, team_name TEXT NOT NULL, played INTEGER, wins INTEGER, losses INTEGER, pf INTEGER, pa INTEGER, diff INTEGER, pts INTEGER, escalation_pts INTEGER, source TEXT NOT NULL, note TEXT);

CREATE TABLE legacy_rows(id INTEGER PRIMARY KEY, batch_id INTEGER NOT NULL REFERENCES import_batches(id), source_page TEXT NOT NULL, source_row INTEGER, raw TEXT NOT NULL, table_name TEXT, row_id INTEGER);

CREATE TABLE match_history(id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL REFERENCES matches(id), changed_at TEXT NOT NULL, changed_by INTEGER NOT NULL REFERENCES users(id), change_type TEXT NOT NULL CHECK(change_type IN('edit','postpone','result','cancel')), old_values TEXT, new_values TEXT, reason TEXT);

CREATE TABLE match_side_link(match_id INTEGER NOT NULL REFERENCES matches(id), lang TEXT NOT NULL, side TEXT NOT NULL, name TEXT NOT NULL, page_slug TEXT, PRIMARY KEY(match_id,lang,side));

CREATE TABLE matches(id INTEGER PRIMARY KEY, tournament_id INTEGER NOT NULL REFERENCES tournaments(id), stage_id INTEGER NOT NULL REFERENCES stages(id), group_id INTEGER REFERENCES groups(id), match_date TEXT, match_time TEXT, court TEXT, venue_id INTEGER REFERENCES venues(id), team_a_id INTEGER REFERENCES teams(id), team_b_id INTEGER REFERENCES teams(id), slot_a TEXT, slot_b TEXT, score_a INTEGER, score_b INTEGER, status TEXT NOT NULL CHECK(status IN('scheduled','finished','postponed','cancelled')), is_walkover INTEGER NOT NULL DEFAULT 0, result_missing INTEGER NOT NULL DEFAULT 0, version INTEGER NOT NULL DEFAULT 1, round_no INTEGER, match_no INTEGER, notes TEXT, poster_order INTEGER, label_a text, label_b text, coach_a TEXT, coach_b TEXT, sheet_verified INTEGER DEFAULT 1, CHECK(team_a_id<>team_b_id), CHECK((team_a_id IS NOT NULL OR slot_a IS NOT NULL) AND (team_b_id IS NOT NULL OR slot_b IS NOT NULL)));

CREATE TABLE names_en(kind text,id integer,name_ar text,name_en text,status text,src text,primary key(kind,id));

CREATE TABLE names_en_v1(
  kind TEXT,
  id INT,
  name_ar TEXT,
  name_en TEXT,
  status TEXT,
  src TEXT
);

CREATE TABLE news(slug text primary key,title_ar text,summary_ar text,body_html text,image text,image_w int,image_h int,image_alt text,published_on text,source_note text,status text default 'published', label text, keywords text, jsonld text);

CREATE TABLE officials(id integer primary key autoincrement,category text not null,name text,honorific text,code text,grade text,role text,branch text,gender_inferred text,note text,source_url text not null,source_page_modified text,fetched_at text not null, display_order integer);

CREATE TABLE permissions(id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE);

CREATE TABLE players(
 id INTEGER PRIMARY KEY,
 full_name_ar TEXT NOT NULL,
 full_name_en TEXT,
 birth_year INTEGER,
 source_url TEXT,
 fetched_at TEXT,
 created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE poll_config(key text primary key,value text,note text);

CREATE TABLE published_differences(id INTEGER PRIMARY KEY, tournament_id INTEGER NOT NULL REFERENCES tournaments(id), group_id INTEGER REFERENCES groups(id), team_id INTEGER REFERENCES teams(id), field TEXT NOT NULL, published_value TEXT, computed_value TEXT, reason TEXT NOT NULL, source TEXT NOT NULL, found_at TEXT NOT NULL);

CREATE TABLE regions(id INTEGER PRIMARY KEY, name_ar TEXT NOT NULL, name_en TEXT, parent_region_id INTEGER REFERENCES regions(id));

CREATE TABLE role_permissions(role_id INTEGER NOT NULL REFERENCES roles(id), permission_id INTEGER NOT NULL REFERENCES permissions(id), PRIMARY KEY(role_id,permission_id));

CREATE TABLE roles(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);

CREATE TABLE rosters(
 id INTEGER PRIMARY KEY,
 player_id INTEGER NOT NULL REFERENCES players(id),
 team_id INTEGER NOT NULL REFERENCES teams(id),
 tournament_id INTEGER NOT NULL REFERENCES tournaments(id),
 jersey_number INTEGER,
 position TEXT,
 source_url TEXT,
 fetched_at TEXT,
 created_at TEXT DEFAULT (datetime('now')),
 UNIQUE(player_id,team_id,tournament_id)
);

CREATE TABLE scoring_rules(id INTEGER PRIMARY KEY, name TEXT NOT NULL, win_pts INTEGER NOT NULL DEFAULT 2, loss_pts INTEGER NOT NULL DEFAULT 1, walkover_winner_pts INTEGER NOT NULL DEFAULT 2, walkover_loser_pts INTEGER NOT NULL DEFAULT 0, walkover_score_winner INTEGER NOT NULL DEFAULT 20, walkover_score_loser INTEGER NOT NULL DEFAULT 0, tiebreak_order TEXT NOT NULL DEFAULT 'pts;diff;pf');

CREATE TABLE seasons(id INTEGER PRIMARY KEY, label TEXT NOT NULL UNIQUE, starts_on TEXT, ends_on TEXT);

CREATE TABLE seo_edit_log(id integer primary key autoincrement,page_key text,field text,old_value text,new_value text,source text,at text);

CREATE TABLE seo_keywords(entity_type text,entity_id integer,phrase text,primary key(entity_type,entity_id,phrase));

CREATE TABLE seo_overrides(page_key text primary key,seo_title text,meta_description text,og_image text,index_status text,note text,updated_by text,updated_at text);

CREATE TABLE seo_pages(page_key text primary key,page_type text,entity_id integer,slug text,seo_title text,meta_description text,canonical_url text,og_image text,index_status text,schema_data text,updated_at text,source text);

CREATE TABLE seo_templates(page_type text,field text,template text,primary key(page_type,field));

CREATE TABLE stages(id INTEGER PRIMARY KEY, tournament_id INTEGER NOT NULL REFERENCES tournaments(id), name_ar TEXT NOT NULL, ordinal INTEGER NOT NULL, has_standings INTEGER NOT NULL DEFAULT 1, stage_type TEXT NOT NULL DEFAULT 'league' CHECK(stage_type IN('league','knockout')), display_ar TEXT);

CREATE TABLE standing_adjustments(id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL REFERENCES groups(id), team_id INTEGER NOT NULL REFERENCES teams(id), points INTEGER NOT NULL, reason TEXT, source TEXT NOT NULL, verified INTEGER NOT NULL DEFAULT 0, note TEXT, created_by INTEGER REFERENCES users(id), created_at TEXT NOT NULL);

CREATE TABLE standings(group_id INTEGER NOT NULL REFERENCES groups(id), team_id INTEGER NOT NULL REFERENCES teams(id), played INTEGER, wins INTEGER, losses INTEGER, pf INTEGER, pa INTEGER, diff INTEGER, pts INTEGER, rank INTEGER, computed_at TEXT, PRIMARY KEY(group_id,team_id));

CREATE TABLE team_alias(alias text not null, team_id integer not null, source text, primary key(alias,team_id));

CREATE TABLE team_page_link(team_id INTEGER NOT NULL REFERENCES teams(id), lang TEXT NOT NULL, ctx TEXT NOT NULL, name TEXT NOT NULL, page_slug TEXT, PRIMARY KEY(team_id,lang,ctx));

CREATE TABLE teams(id INTEGER PRIMARY KEY, club_id INTEGER NOT NULL REFERENCES clubs(id), squad_label TEXT, name_ar TEXT NOT NULL, name_en TEXT, team_code TEXT, team_display_name TEXT, slug TEXT, UNIQUE(club_id,squad_label));

CREATE TABLE tournament_champion(tournament_id integer primary key,champion text);

CREATE TABLE tournament_teams(tournament_id INTEGER NOT NULL REFERENCES tournaments(id), team_id INTEGER NOT NULL REFERENCES teams(id), registered_on TEXT, status TEXT NOT NULL DEFAULT 'participating' CHECK(status IN('participating','withdrawn','excluded')), note TEXT, withdrawn integer default 0, PRIMARY KEY(tournament_id,team_id));

CREATE TABLE tournaments(id INTEGER PRIMARY KEY, season_id INTEGER NOT NULL REFERENCES seasons(id), region_id INTEGER NOT NULL REFERENCES regions(id), age_group_id INTEGER NOT NULL REFERENCES age_groups(id), scoring_rule_id INTEGER NOT NULL REFERENCES scoring_rules(id), name_ar TEXT NOT NULL, name_en TEXT, starts_on TEXT, ends_on TEXT, status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN('draft','active','finished')), UNIQUE(season_id,region_id,age_group_id,name_ar));

CREATE TABLE user_roles(user_id INTEGER NOT NULL REFERENCES users(id), role_id INTEGER NOT NULL REFERENCES roles(id), region_id INTEGER REFERENCES regions(id), tournament_id INTEGER REFERENCES tournaments(id), PRIMARY KEY(user_id,role_id,region_id,tournament_id));

CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE, active INTEGER NOT NULL DEFAULT 1);

CREATE TABLE venue_ads(
 id integer primary key, venue_id integer references venues(id), phone text, address_ar text,
 features_ar text, booking_ar text, audience_ar text, rent_status text, source text, added_on text);

CREATE TABLE "venue_alias"(
 id INTEGER PRIMARY KEY,
 alias TEXT NOT NULL,
 place_id INTEGER,
 venue_id INTEGER,
 source TEXT,
 UNIQUE(alias,venue_id)
);

CREATE TABLE venue_places(id integer primary key,key text unique,name_ar text not null,gov text,area text,map_url text,location_source text,rental text,rental_source text,notes text,kind text,courts integer,updated_at text, rental_status text not null default 'unverified', rental_verified_at text, verified_at text, address text, address_source text, area_source text, lat real, lon real, gmaps_name text, loc_status text, loc_checked text);

CREATE TABLE venues(id INTEGER PRIMARY KEY, name_ar TEXT NOT NULL, region_id INTEGER REFERENCES regions(id), map_url TEXT);

CREATE INDEX ix_ca_club on coach_assignments(club_id);

CREATE INDEX ix_ca_coach on coach_assignments(coach_id);

CREATE INDEX ix_ca_team on coach_assignments(team_id);

CREATE INDEX ix_clubs_master ON clubs(master_club_code);

CREATE INDEX ix_clubs_region ON clubs(region_id);

CREATE INDEX ix_matches_a_date ON matches(team_a_id,match_date);

CREATE INDEX ix_matches_b_date ON matches(team_b_id,match_date);

CREATE INDEX ix_matches_date_status ON matches(match_date,status);

CREATE INDEX ix_matches_tourn_date ON matches(tournament_id,match_date);

CREATE INDEX ix_matches_venue_date ON matches(venue_id,match_date);

CREATE INDEX ix_off_cat on officials(category);

CREATE INDEX ix_players_name ON players(full_name_ar);

CREATE INDEX ix_rosters_player ON rosters(player_id);

CREATE INDEX ix_rosters_team ON rosters(team_id);

CREATE INDEX ix_rosters_tourn ON rosters(tournament_id);

CREATE INDEX ix_teams_club ON teams(club_id);

CREATE INDEX ix_venue_alias_alias ON venue_alias(alias);

CREATE UNIQUE INDEX ux_match_pair_day ON matches(group_id, match_date, min(team_a_id,team_b_id), max(team_a_id,team_b_id)) WHERE group_id IS NOT NULL AND match_date IS NOT NULL AND team_a_id IS NOT NULL AND team_b_id IS NOT NULL;

CREATE UNIQUE INDEX ux_teams_slug ON teams(slug);

CREATE VIEW rosters_public AS
SELECT r.* FROM rosters r
JOIN tournaments t ON t.id=r.tournament_id
JOIN age_groups a ON a.id=t.age_group_id
WHERE a.code IN ('men-senior','women-senior');

CREATE TRIGGER matches_chk_ins BEFORE INSERT ON matches BEGIN SELECT RAISE(ABORT,'invalid match: negative, incomplete or missing score') WHERE NEW.score_a<0 OR NEW.score_b<0 OR (NEW.score_a IS NULL)<>(NEW.score_b IS NULL) OR (NEW.status='finished' AND NEW.score_a IS NULL AND COALESCE(NEW.result_missing,0)=0); END;

CREATE TRIGGER matches_chk_upd BEFORE UPDATE ON matches BEGIN SELECT RAISE(ABORT,'invalid match: negative, incomplete or missing score') WHERE NEW.score_a<0 OR NEW.score_b<0 OR (NEW.score_a IS NULL)<>(NEW.score_b IS NULL) OR (NEW.status='finished' AND NEW.score_a IS NULL AND COALESCE(NEW.result_missing,0)=0); END;

