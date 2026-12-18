"""LLM client: Groq and any other OpenAI-compatible provider, with fail-over, per-model rate limits and retries.

Model specs:
    "openai/gpt-oss-120b"          -> default provider (groq if GROQ_API_KEY is set, else custom)
    "custom:gpt-4o-mini"           -> model of the LLM_BASE_URL provider (OpenAI, OpenRouter, Ollama, vLLM, ...)
The order of models in each pool comes from the .env file. A model that is rate-limited or unknown is skipped.
"""
import asyncio, json, re, time
from collections import defaultdict, deque
import httpx
import config as C
from db import llm_stat

PROVIDERS = {
    "groq": dict(base="https://api.groq.com/openai/v1", key=C.GROQ_API_KEY),
    "custom": dict(base=C.LLM_BASE_URL, key=C.LLM_API_KEY or C.GROQ_API_KEY),
}


def split_model(spec):
    spec = spec.strip()
    for p in ("groq", "custom"):
        if spec.startswith(p + ":"):
            return p, spec[len(p) + 1:]
    return C.LLM_DEFAULT_PROVIDER, spec


def _pool(main, small, extra):
    big = [main]
    if C.CUSTOM_MODEL: big.append("custom:" + C.CUSTOM_MODEL if not C.CUSTOM_MODEL.startswith("custom:") else C.CUSTOM_MODEL)
    big += [x for x in extra if x]
    big.append(C.GROQ_FALLBACK_MODEL)
    sm = [small] + [x for x in extra if x] + [C.GROQ_FALLBACK_MODEL, main]
    if C.CUSTOM_SMALL_MODEL: sm.insert(0, "custom:" + C.CUSTOM_SMALL_MODEL)
    elif C.CUSTOM_MODEL and not C.GROQ_API_KEY: sm.insert(0, "custom:" + C.CUSTOM_MODEL)
    return list(dict.fromkeys([x for x in big if x])), list(dict.fromkeys([x for x in sm if x]))


POOL_BIG, POOL_SMALL = _pool(C.GROQ_MODEL, C.GROQ_SMALL_MODEL, C.GROQ_EXTRA_MODELS)
if C.MODELS_ANSWER: POOL_BIG = C.MODELS_ANSWER
if C.MODELS_FAST: POOL_SMALL = C.MODELS_FAST

used = defaultdict(deque)      # model -> deque[(ts, tokens)]
cooling = {}                   # model -> time until rate limit expires
DEAD = set()
NOJSON = set()
CALLS = defaultdict(int)       # model -> calls (for tests/health)
FAILS = defaultdict(int)


def limit_of(m):
    return C.MODEL_TPM.get(m) or C.MODEL_TPM.get(split_model(m)[1]) or C.TPM_LIMIT


def tokens_used(m):
    d = used[m]
    t = time.time()
    while d and t - d[0][0] > 60: d.popleft()
    return sum(n for _, n in d)


def load(m):
    return tokens_used(m) / max(1, limit_of(m))


def is_cooling(m):
    return cooling.get(m, 0) > time.time()


def budget_ok(frac=0.5, models=None):
    return any(not is_cooling(m) and m not in DEAD and load(m) < frac for m in (models or POOL_SMALL))


def schedule(models, js=False):
    """Return healthy candidates, preferring ready and lightly loaded models.

    If every model is cooling, llm_chain() decides whether a very short wait is
    reasonable or whether it should return a retryable service error. Do not
    silently put cooling/dead models back into the call order.
    """
    unique = list(dict.fromkeys(models))
    healthy = [m for m in unique if m not in DEAD]
    json_capable = [m for m in healthy if m not in NOJSON] if js else healthy
    candidates = json_capable or healthy
    return sorted(candidates, key=lambda m: (is_cooling(m), load(m), m))


def retry_after(r):
    try:
        if r.headers.get("retry-after"): return float(r.headers["retry-after"])
    except (ValueError, TypeError):
        pass
    m = re.search(r"try again in (?:(\d+)m)?([\d.]+)(ms|s)", r.text or "")
    if not m: return 3.0
    sec = float(m.group(2)) / (1000 if m.group(3) == "ms" else 1)
    return sec + 60 * int(m.group(1) or 0)


MAX_WAIT = 20.0   # seconds a student may wait for a quota window


class LLMError(RuntimeError):
    pass


async def llm(model, msgs, js=False, temp=0.2, patient=True, effort=None, max_tokens=None, timeout=75):
    """Call one model. Raises LLMError on failure."""
    prov, name = split_model(model)
    p = PROVIDERS[prov]
    if not p["base"] or not p["key"]:
        DEAD.add(model)
        raise LLMError(f"provider '{prov}' is not configured (no API key / base URL)")
    body = {"model": name, "messages": msgs, "temperature": temp}
    if js: body["response_format"] = {"type": "json_object"}
    if name.startswith("openai/gpt-oss") or re.match(r"gpt-oss", name):
        body["reasoning_effort"] = effort or C.REASONING_EFFORT
        body["max_completion_tokens"] = max_tokens or (1600 if js else 2600)   # reasoning tokens are included
    elif max_tokens:
        body["max_tokens"] = max_tokens
    async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=15)) as c:
        for attempt in range(3):
            CALLS[model] += 1
            try:
                r = await c.post(f"{p['base']}/chat/completions", headers={"Authorization": f"Bearer {p['key']}"}, json=body)
            except (httpx.HTTPError, OSError) as e:
                llm_stat(model, 0, fail=True); FAILS[model] += 1
                if attempt < 2:
                    await asyncio.sleep(0.8 * (attempt + 1))
                    continue
                # Briefly cool a repeatedly unreachable endpoint so every new
                # incoming chat message does not immediately hit the same outage.
                cooling[model] = max(cooling.get(model, 0), time.time() + 3.0)
                raise LLMError(f"network error ({type(e).__name__})")
            if r.status_code == 400 and "reasoning_effort" in r.text and "reasoning_effort" in body:
                body.pop("reasoning_effort", None); continue
            if r.status_code == 400 and js and "response_format" in body and "json" in r.text.lower():
                body.pop("response_format"); NOJSON.add(model); continue
            if r.status_code == 413 and body.get("max_completion_tokens", 0) > 900 and attempt < 2:
                body["max_completion_tokens"] //= 2; body["reasoning_effort"] = "low"; continue
            if r.status_code == 429:
                wait = max(0.5, retry_after(r))
                cooling[model] = max(cooling.get(model, 0), time.time() + wait)
                llm_stat(model, 0, fail=True); FAILS[model] += 1
                # Retry one short quota window on the final candidate only. For
                # earlier candidates, immediately allow another model to serve
                # the request instead of waiting on a known-limited model.
                if patient and attempt < 2 and wait <= 4:
                    await asyncio.sleep(wait + 0.25)
                    continue
                break
            if r.status_code in (408, 425, 500, 502, 503, 504, 529):
                if attempt < 2:
                    await asyncio.sleep(0.8 * (attempt + 1))
                    continue
                cooling[model] = max(cooling.get(model, 0), time.time() + 3.0)
            break
    if r.status_code == 404 and "model_not_found" in r.text: DEAD.add(model)
    if r.status_code == 401: DEAD.add(model)
    if r.status_code >= 400:
        llm_stat(model, 0, fail=True); FAILS[model] += 1
        raise LLMError(f"{prov} {r.status_code} ({name}): {(r.text or '')[:600]}")
    try:
        data = r.json()
    except Exception:
        raise LLMError("provider returned non-JSON")
    tok = (data.get("usage") or {}).get("total_tokens", 0)
    used[model].append((time.time(), tok)); llm_stat(model, tok)
    try:
        txt = (data["choices"][0]["message"].get("content") or "")
    except Exception:
        raise LLMError("unexpected provider response")
    txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip()
    if not txt:
        llm_stat(model, 0, fail=True); FAILS[model] += 1
        cooling[model] = max(cooling.get(model, 0), time.time() + 1.5)
        raise LLMError("provider returned an empty answer")
    return txt


async def llm_chain(models, msgs, js=False, temp=0.2, effort=None, max_tokens=None, timeout=75):
    ms = schedule(models, js)
    if not ms:
        raise LLMError("no healthy model is configured")
    ready = [m for m in ms if not is_cooling(m)]
    if not ready:
        # Wait for a short quota window instead of showing the student an error.
        wait = max(0.0, min(cooling.get(m, 0) for m in ms) - time.time())
        if wait <= (1.25 if js else MAX_WAIT):
            await asyncio.sleep(wait + 0.1)
            ready = [m for m in ms if not is_cooling(m)]
        if not ready:
            raise LLMError("all configured models are temporarily rate-limited or unavailable")
    err = None
    for attempt in range(2):
        for i, m in enumerate(ready):
            try:
                return await llm(m, msgs, js, temp, patient=(i == len(ready) - 1), effort=effort, max_tokens=max_tokens, timeout=timeout)
            except Exception as e:
                err = e
                print("LLM FAIL:", m, str(e)[:700])
        # Second round only for the answer itself, after a short rate-limit window.
        waits = [cooling.get(m, 0) - time.time() for m in ms if m not in DEAD and is_cooling(m)]
        if js or attempt or not waits or min(waits) > MAX_WAIT: break
        await asyncio.sleep(max(0.0, min(waits)) + 0.2)
        ready = [m for m in schedule(models, js) if not is_cooling(m)]
    raise err or LLMError("no model available")


async def small(msgs, js=False, temp=0.2, effort=None, timeout=45, max_tokens=None):
    return await llm_chain(POOL_SMALL, msgs, js, temp, effort=effort or C.REASONING_EFFORT, max_tokens=max_tokens, timeout=timeout)


async def big(msgs, effort=None, max_tokens=None, timeout=90):
    return await llm_chain(POOL_BIG, msgs, False, 0.2, effort=effort or C.ANSWER_EFFORT, max_tokens=max_tokens, timeout=timeout)


def parse_json(txt, default=None):
    """Tolerant JSON extraction: models sometimes wrap JSON in prose or code fences."""
    if isinstance(txt, (dict, list)): return txt
    s = str(txt or "").strip()
    s = re.sub(r"^```(?:json)?|```$", "", s, flags=re.M).strip()
    try: return json.loads(s)
    except Exception: pass
    m = re.search(r"[\[{]", s)
    if not m: return default
    for end in range(len(s), m.start(), -1):
        cand = s[m.start():end]
        try: return json.loads(cand)
        except Exception: continue
    # remove trailing commas and try again
    cand = re.sub(r",\s*([}\]])", r"\1", s[m.start():])
    try: return json.loads(cand)
    except Exception: return default


def model_status():
    return {m: {"load_pct": round(100 * load(m)), "rate_limited": is_cooling(m), "unavailable": m in DEAD,
                "calls": CALLS[m], "fails": FAILS[m]} for m in dict.fromkeys(POOL_BIG + POOL_SMALL)}
