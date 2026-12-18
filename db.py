"""SQLite storage (one connection, one lock, WAL). All access goes through q/rows/one/kv."""
import json, sqlite3, threading, time
import config as C

db = sqlite3.connect(C.DB_FILE, check_same_thread=False, timeout=30)
db.row_factory = sqlite3.Row
db.execute("pragma journal_mode=WAL")
db.execute("pragma synchronous=NORMAL")
LOCK = threading.RLock()
now = lambda: int(time.time())

SCHEMA = """
create table if not exists conv(id integer primary key, channel text, ext text, name text, lang text, status text, unread int, updated int);
create table if not exists msg(id integer primary key, conv int, role text, text text, sources text, ts int);
create table if not exists faq(id integer primary key, canon text unique, count int, texts text, pinned int default 0);
create table if not exists gaps(id integer primary key, question text, conv int, ts int);
create table if not exists kv(k text primary key, v text);
create table if not exists fb(id integer primary key, msg int unique, conv int, val int, ts int, kind text not null default 'vote');
create table if not exists audit(id integer primary key, ts int, ip text, action text, target text, detail text);
create table if not exists admin_session(sid text primary key, csrf text, created int, expires int, ip text, role text not null default 'admin');
create table if not exists acache(id integer primary key, lang text, q text, qn text, tokens text, answer text, sources text,
  kb_ver text, status text default 'pending', hits int default 0, created int, updated int, conv int, chip int default 0,
  canon text, canon_ru text, canon_zh text, canon_ar text, checked_by text, checked_at int, note text, via text);
create table if not exists llm_stats(day text, model text, calls int default 0, tokens int default 0, fails int default 0, primary key(day, model));
create table if not exists q_ticket(
  id integer primary key, token text unique, conv int, channel text, ext text,
  name text, name_input text, lang text, phone text, email text,
  no integer, qdate text, priority text default 'normal', status text default 'waiting',
  desk integer, seq real, created int, called_at int, served_at int, done_at int,
  fields text default '{}', code text, reissued_from int, reissued_to int,
  last_notice_ahead int default -1, last_notice_ts int default 0, reminded int default 0,
  noshow_count int default 0, version int default 0, note text);
create table if not exists q_announce(id integer primary key, ts int, kind text, no integer, desk integer, urgent int default 0, extra text);
create table if not exists q_event(id integer primary key, ts int, ticket int, kind text, detail text);
create index if not exists q_ticket_date on q_ticket(qdate, status);
create index if not exists q_ticket_token on q_ticket(token);
create index if not exists q_announce_ts on q_announce(ts);
"""

CONV_COLS = [("pref", "text"), ("profile", "text"), ("waiting_since", "int"), ("missed", "int default 0"), ("rev", "int default 0"),
             ("sev", "text default 'normal'"), ("sev_reason", "text"), ("sev_ts", "int"), ("tg_name", "text"), ("phone", "text")]
MSG_COLS = [("level", "text"), ("auto_level", "text"), ("reason", "text"), ("level_by", "text"), ("reviewed", "int default 0"),
            ("ru", "text"), ("orig", "text"), ("before", "text"), ("tg_mid", "int"), ("summary", "text"), ("cached", "int default 0"),
            ("latency_ms", "int"), ("tg_chat", "int")]


def init():
    with LOCK:
        db.executescript(SCHEMA)
        for tbl, cols in (("conv", CONV_COLS), ("msg", MSG_COLS)):
            have = {r[1] for r in db.execute(f"pragma table_info({tbl})")}
            for col, typ in cols:
                if col not in have:
                    try:
                        db.execute(f"alter table {tbl} add column {col} {typ}")
                    except sqlite3.OperationalError as e:
                        print("DB MIGRATION:", e)
        # Split conversation ratings (1–5) from per-answer thumbs votes (-1/+1).
        # Older installations have only `val`; add a type and backfill rating prompts
        # by their durable source marker so the analytics never mixes the two.
        have_fb = {r[1] for r in db.execute("pragma table_info(fb)")}
        if "kind" not in have_fb:
            db.execute("alter table fb add column kind text not null default 'vote'")
        db.execute("""update fb set kind='rating'
                      where kind!='rating' and val between 1 and 5
                      and msg in (select id from msg where sources like '%rating_request%')""")
        db.execute("create index if not exists fb_kind_ts on fb(kind,ts)")
        # Session privilege separation: an old session has no recorded role, so
        # invalidate all pre-migration sessions rather than accidentally upgrading
        # a queue-only login to a full administrator session.
        have_sessions = {r[1] for r in db.execute("pragma table_info(admin_session)")}
        if "role" not in have_sessions:
            db.execute("alter table admin_session add column role text not null default 'admin'")
            db.execute("delete from admin_session")
        db.commit()


def q(sql, *a):
    with LOCK:
        c = db.execute(sql, a)
        db.commit()
        return c


def rows(sql, *a):
    with LOCK:
        return [dict(r) for r in db.execute(sql, a)]


def one(sql, *a):
    r = rows(sql, *a)
    return r[0] if r else None


def kv(k, d=""):
    r = one("select v from kv where k=?", k)
    return r["v"] if r else d


def kv_set(k, v):
    q("insert or replace into kv values(?,?)", k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))


def kv_json(k, default):
    try:
        return json.loads(kv(k, ""))
    except Exception:
        return default


def audit(ip, action, target="", detail=""):
    q("insert into audit(ts,ip,action,target,detail) values(?,?,?,?,?)", now(), (ip or "")[:60], action[:60], str(target)[:120], str(detail)[:400])


def llm_stat(model, tokens=0, fail=False):
    d = C.day_of(now()).isoformat()
    with LOCK:
        db.execute("insert or ignore into llm_stats(day,model) values(?,?)", (d, model))
        db.execute("update llm_stats set calls=calls+1, tokens=tokens+?, fails=fails+? where day=? and model=?", (tokens, 1 if fail else 0, d, model))
        db.commit()


init()
