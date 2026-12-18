"""Configuration for FEFU Guide v10.

Every value can be set in .env. Nothing here talks to the network.
"""
import os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(ROOT, ".env")


def _load_env_fallback(path):
    """Read the simple KEY=VALUE .env format without third-party dependencies."""
    if not os.path.isfile(path):
        return
    try:
        with open(path, "r", encoding="utf-8-sig") as stream:
            for raw in stream:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("export "):
                    line = line[7:].lstrip()
                key, sep, value = line.partition("=")
                key = key.strip()
                if not sep or not key or not (key[0].isalpha() or key[0] == "_"):
                    continue
                if not all(ch.isalnum() or ch == "_" for ch in key):
                    continue
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
                    value = value[1:-1]
                elif " #" in value:
                    value = value.split(" #", 1)[0].rstrip()
                # Preserve non-empty environment values, but let .env fill blanks.
                if not os.getenv(key, "").strip():
                    os.environ[key] = value
    except OSError:
        pass


# Read simple KEY=VALUE entries ourselves first. This also fills environment keys
# that exist but are blank, and works even when python-dotenv is not installed.
_load_env_fallback(ENV_FILE)
try:
    from dotenv import load_dotenv
    # Optional: retain python-dotenv support for its additional syntax features.
    load_dotenv(dotenv_path=ENV_FILE, override=False)
except Exception:
    pass

VERSION = "11.0"


def _env(k, d=""):
    v = os.getenv(k)
    return d if v is None else v.strip()


def _int(k, d):
    try:
        return int(_env(k, str(d)))
    except ValueError:
        return d


def _float(k, d):
    try:
        return float(_env(k, str(d)))
    except ValueError:
        return d


def _bool(k, d=False):
    v = _env(k, "1" if d else "0").lower()
    return v in ("1", "true", "yes", "on")


def _csv(v):
    return [x.strip() for x in (v or "").split(",") if x.strip()]


# ------------------------------------------------------------------ secrets / bots
GROQ_API_KEY = _env("GROQ_API_KEY")
TELEGRAM_BOT_TOKEN = _env("TELEGRAM_BOT_TOKEN")
TELEGRAM_BOT_USERNAME = _env("TELEGRAM_BOT_USERNAME", "FEFU_Guide_bot").lstrip("@")
ADMIN_TOKEN = _env("ADMIN_TOKEN", "change-me")
QUEUE_TOKEN = _env("QUEUE_TOKEN", "")  # separate token for /queue page only; if empty falls back to ADMIN_TOKEN
TG_API_BASE = _env("TG_API_BASE", "https://api.telegram.org").rstrip("/")
TG_PROXY = _env("TG_PROXY")   # optional, e.g. http://127.0.0.1:10809 or socks5://127.0.0.1:10808
PUBLIC_BASE_URL = _env("PUBLIC_BASE_URL", "").rstrip("/")   # e.g. https://fefu-guide.example.org (links in messages)

def _project_path(name, default):
    """Resolve configured relative paths from the project root, not the shell CWD."""
    value = os.path.expanduser(_env(name, default) or default)
    if value == ":memory:":
        return value
    return os.path.abspath(value if os.path.isabs(value) else os.path.join(ROOT, value))


DB_FILE = _project_path("DB_FILE", "data.db")
KNOWLEDGE_DIR = _project_path("KNOWLEDGE_DIR", "knowledge")
STATIC_DIR = os.path.join(ROOT, "static")
TARIFF_FILE = _project_path("TARIFF_FILE", "tariffs.json")
FIXED_FACTS_FILE = _project_path("FIXED_FACTS_FILE", "fixed_facts.txt")
INDEX_FILE = os.path.join(KNOWLEDGE_DIR, ".index_cache.json")

# ------------------------------------------------------------------ time
TZ_NAME = _env("TZ_NAME", "Asia/Vladivostok")
WORK_HOURS = _env("WORK_HOURS", "09:00-17:00")          # empty = always inside working hours
TRUST_PROXY = _bool("TRUST_PROXY")
RETENTION_DAYS = _int("RETENTION_DAYS", 0)
HANDOFF_MINUTES = _int("HANDOFF_MINUTES", 15)
SESSION_HOURS = _int("SESSION_HOURS", 12)
COOKIE_SECURE = _env("COOKIE_SECURE", "").lower()   # auto|always|never (default auto: https -> secure)
COOKIE_NAME = _env("COOKIE_NAME", "fefu_sid")
LOGIN_LOCKOUT = _bool("LOGIN_LOCKOUT", True)
# Hall screen (/display), printable QR (/qr), the daily code and live queue state are reachable only from the
# internal network (or by a logged-in staff session). Set DISPLAY_INTERNAL_ONLY=0 to open them (not recommended).
DISPLAY_INTERNAL_ONLY = _bool("DISPLAY_INTERNAL_ONLY", True)
INTERNAL_NETS = [x.strip() for x in _env("INTERNAL_NETS", "127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,::1/128,fc00::/7,fe80::/10").split(",") if x.strip()]
MIN_SECRET_LEN = max(8, _int("MIN_SECRET_LEN", 32))


def now_local():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo(TZ_NAME))
    except Exception:
        return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=10)


def today_local():
    return now_local().date()


def day_of(ts):
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.fromtimestamp(ts, ZoneInfo(TZ_NAME)).date()
    except Exception:
        return (datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=10)).date()


# ------------------------------------------------------------------ LLM
LLM_BASE_URL = _env("LLM_BASE_URL", "").rstrip("/")     # any OpenAI-compatible API (OpenAI, OpenRouter, Ollama, vLLM...)
LLM_API_KEY = _env("LLM_API_KEY", "")
LLM_DEFAULT_PROVIDER = "groq" if GROQ_API_KEY else ("custom" if LLM_BASE_URL else "groq")
GROQ_MODEL = _env("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_SMALL_MODEL = _env("GROQ_SMALL_MODEL", "openai/gpt-oss-20b")
GROQ_FALLBACK_MODEL = _env("GROQ_FALLBACK_MODEL", "openai/gpt-oss-20b")
GROQ_EXTRA_MODELS = _csv(_env("GROQ_EXTRA_MODELS"))
CUSTOM_MODEL = _env("CUSTOM_MODEL", "")                 # used when no Groq key, or add custom:model to the lists
CUSTOM_SMALL_MODEL = _env("CUSTOM_SMALL_MODEL", "")
MODELS_ANSWER = _csv(_env("MODELS_ANSWER"))
MODELS_FAST = _csv(_env("MODELS_FAST"))
TPM_LIMIT = _int("TPM_LIMIT", 8000)
MODEL_TPM = {}
for _p in _csv(_env("MODEL_TPM")):
    try:
        _k, _v = _p.split("="); MODEL_TPM[_k.strip()] = int(_v)
    except ValueError:
        pass
REASONING_EFFORT = _env("REASONING_EFFORT", "low")
ANSWER_EFFORT = _env("ANSWER_EFFORT", "medium")
VERIFY_ANSWERS = _bool("VERIFY_ANSWERS", True)
TOP_K = _int("TOP_K", 8)
MIN_SCORE = _float("MIN_SCORE", 0.5)
FULL_CONTEXT_CHARS = _int("FULL_CONTEXT_CHARS", 12000)
PINNED_DOCS = [x.lower() for x in _csv(_env("PINNED_DOCS", "Current Prices Confirmed"))]
ENRICH = _bool("ENRICH", False)
SUMMARY_LANG = _env("SUMMARY_LANG", "Russian")
KB_LANG = _env("KB_LANG", "ru")
UNIVERSITY_NAME = _env("UNIVERSITY_NAME", "Far Eastern Federal University (FEFU)")

# answer cache ("memory"): answers that were reviewed by staff
ACACHE_AUTO = _bool("ACACHE_AUTO", False)      # 1 = new answers become usable after automatic checks without review
ACACHE_MIN_SIM = _float("ACACHE_MIN_SIM", 0.84)

# answer style / contacts
SHOW_PHONES = _bool("SHOW_PHONES", False)                  # 0 = e-mail only; phone numbers only when the student asks for them
ALLOW_GENERAL_ANSWERS = _bool("ALLOW_GENERAL_ANSWERS", True)  # short, clearly labelled general-knowledge answers for everyday-life questions that no document covers

# ------------------------------------------------------------------ queue
QUEUE_SECRET = _env("QUEUE_SECRET")
# Ignore the example template value: if unset, qsystem creates a cryptographic
# secret once and persists it in SQLite, rather than accepting a public placeholder.
if QUEUE_SECRET.lower().startswith(("replace-with-", "your-", "example-")):
    QUEUE_SECRET = ""
QUEUE_NOTIFY_AHEAD = _int("QUEUE_NOTIFY_AHEAD", 10)
QUEUE_NOTIFY_MIN_GAP = _int("QUEUE_NOTIFY_MIN_GAP", 120)   # seconds between position updates for one student
QUEUE_NOSHOW_MIN = _int("QUEUE_NOSHOW_MIN", 5)             # minutes after a call before staff can mark "no-show"
QUEUE_REMIND_MIN = _int("QUEUE_REMIND_MIN", 10)            # minutes after the no-show question before a reminder
QUEUE_WEB_DISPLAY = True

QUEUE_DEFAULTS = {"voice_ru": "", "voice_en": "", "pitch": 1.0,
    "require_approval": True,   # QR registrations wait until staff verify them
    "service_name": "Виза и регистрация (E744)",   # what the queue is for
    "office": "E744",
    "desks": 1,                                     # number of windows
    "avg_minutes": 5,                               # average service time per student
    "capacity": 80,                                 # planned number of students per day (0 = unlimited)
    "work_from": "09:00", "work_to": "18:00",
    "accept_new": True,                             # accept new QR registrations
    "sound_ru": True, "sound_en": True,             # voice announcements on the display screen
    "volume": 0.78, "rate": 0.94, "repeat": 1,
    "show_waiting_count": True,
    "show_names": False,                 # show initials + surname on the public display by default
    "auto_noshow": False,                           # auto-mark as no-show N minutes after call (off by default)
    "auto_noshow_min": 10,
}

# ------------------------------------------------------------------ HTTP / security
MAX_BODY_BYTES = _int("MAX_BODY_BYTES", 64 * 1024)
RATE_CHAT = _int("RATE_CHAT_PER_MIN", 30)
RATE_LOGIN_FAILS = 5
LOGIN_LOCK_MIN = 15
SOS_PER_MIN = 5
