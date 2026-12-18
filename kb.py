"""Knowledge base: load knowledge/*.md|txt, chunk, index (BM25 + glossary expansion + fuzzy + RRF fusion)."""
import glob, hashlib, json, os, re, threading
from collections import defaultdict, Counter
import config as C
import search as S
import glossary

MAX_CHUNK = 1400
CTX_CHARS = 16000


def load_tariffs():
    try:
        with open(C.TARIFF_FILE, encoding="utf8") as f:
            return json.load(f)
    except Exception as e:
        print("TARIFFS FAIL:", repr(e)); return None


def tariff_markdown():
    """Knowledge-base text generated from tariffs.json so the chatbot and the calculator can never disagree."""
    T = load_tariffs()
    if not T: return ""
    o = T["order"]; rub = lambda n: f"{n:,}".replace(",", " ") + " RUB"
    scope = T["scope_note"]["en"]
    out = ["## How much does the dormitory cost per month on Russky Island (Student tariff)",
           "Also known as: dormitory price, dormitory cost, hostel price, accommodation cost, rent, how much is the dormitory, student tariff, "
           "стоимость общежития, цена проживания, тариф Студенческий, сколько стоит общежитие, سعر السكن الجامعي, تكلفة السكن, سعر الغرفة, 宿舍费用, 住宿费.",
           f"Source: {o['title']}. In force from {o['effective']}; it replaces the {o['replaces']}. Prices are in rubles per month, {T['vat']}. "
           "'Per room' = the whole room for one resident; 'per bed' = the price of one bed place. The price depends on the building and the room type; there is no single flat price. "
           f"IMPORTANT: {scope}"]
    for g in T["groups"]:
        out.append(f"## Dormitory prices per month: {g['n']['en']}")
        out.append(f"Also known as: {g['n']['ru']}, {g['n']['ar']}, {g['n']['zh']}, dormitory price, стоимость общежития. Student tariff from {o['effective']} (order {o['number']}), RUB per month. {scope}")
        out += [f"- {r['n']['en']} ({r['n']['ru']}): {rub(r['price'])} per {r['unit']}" + (" (air-conditioned: discounts do not apply)" if r["ac"] else "")
                for r in T["rooms"] if r["group"] == g["id"]]
    d = T["discounts"]; gn = {g["id"]: g["buildings"] for g in T["groups"]}
    scope_b = ", ".join(("buildings " if g != "ayax" else "") + gn[g] for g in T["discount_groups"])
    out.append("## Dormitory discounts and free accommodation for privileged categories (Student tariff)")
    out.append("Also known as: dormitory discount, free dormitory, льготы, скидка на общежитие, бесплатное общежитие, خصم السكن, سكن مجاني, 住宿优惠, 免费住宿. "
               f"Valid only in {scope_b} and not for air-conditioned rooms (2-bed and 3-bed rooms with air conditioning). Applies to students of all forms of study.")
    out.append(f"- {d['half']['pct']}% discount: " + "; ".join(d["half"]["who_en"]) + ".")
    out.append(f"- Free accommodation ({d['free']['pct']}% discount): " + "; ".join(d["free"]["who_en"]) + ".")
    out.append("## Dormitory: children living with a student, and services included in the price")
    out.append(f"Children under 18 living with a student: without a separate bed {rub(T['children_fee']['without_bed'])} per month for each child; with a separate bed the price per bed of that room type applies. "
               "Included in the price. Buildings 4-5: " + "; ".join(T["included_en"]["b45"]) + ". Buildings 6-11 and Maly Ayax: " + "; ".join(T["included_en"]["b611_ayax"]) + ".")
    return "\n\n".join(out).replace("\n\n- ", "\n- ")


def split_chunks(txt):
    """One chunk per heading, long sections split on blank lines; heading repeated in each part."""
    out = []
    for sec in re.split(r"\n(?=#{1,3} )", txt):
        head = sec.split("\n", 1)[0] if sec.startswith("#") else ""
        buf = ""
        for p in re.split(r"\n\s*\n", sec):
            if len(buf) + len(p) > MAX_CHUNK and buf.strip(): out.append(buf.strip()); buf = head + "\n"
            buf += p + "\n\n"
        if buf.strip(): out.append(buf.strip())
    return out


class KB:
    def __init__(self):
        self.docs = []          # dicts: file, name, title, section, url, text
        self.names = []         # display names (file names) for the picker
        self.bm = S.BM25()
        self.total = 0
        self.version = "0"
        self.lock = threading.RLock()

    # ---------------------------------------------------------------- loading
    def load(self):
        docs = []
        for f in sorted(glob.glob(os.path.join(C.KNOWLEDGE_DIR, "*"))):
            if not f.endswith((".md", ".txt")): continue
            name = os.path.splitext(os.path.basename(f))[0]
            if name.startswith("_"): continue
            try:
                with open(f, encoding="utf8") as source:
                    txt = source.read()
            except Exception as e:
                print("KB READ FAIL:", f, e)
                continue
            m = re.match(r"url:\s*(\S+)\s*\n", txt); url = m.group(1) if m else ""
            if m: txt = txt[m.end():]
            m = re.match(r"\s*#\s+(.+)\n", txt); title = m.group(1).strip() if m else name.replace("_", " ")
            for ch in split_chunks(txt):
                sec = ""
                hm = re.match(r"#{1,3}\s+(.+)", ch)
                if hm: sec = hm.group(1).strip()
                docs.append(dict(file=f, name=name.replace("_", " "), title=title, section=sec, url=url, text=ch))
        md = tariff_markdown()
        if md:
            for ch in split_chunks(md):
                hm = re.match(r"#{1,3}\s+(.+)", ch)
                docs.append(dict(file="tariffs.json", name="FEFU Dormitory Accommodation Prices Official Order Confirmed", title="FEFU Dormitory Accommodation Prices Official Order Confirmed",
                                 section=hm.group(1).strip() if hm else "", url="", text=ch))
        with self.lock:
            self.docs = docs
            toks = []
            for d in docs:
                d["tok"] = S.terms(f'{d["title"]} {d["section"]} {d["text"]}')
                toks.append(d["tok"])
            self.bm.build(toks)
            self.total = sum(len(d["text"]) for d in docs)
            self.names = list(dict.fromkeys(d["name"] for d in docs))
            self.version = hashlib.md5("".join(d["text"] for d in docs).encode("utf8")).hexdigest()[:12]
            self.by_name = defaultdict(list)
            for d in docs: self.by_name[d["name"]].append(d)
        return self

    @property
    def N(self): return len(self.docs)

    # ---------------------------------------------------------------- retrieval
    def pick(self, ids):
        out = []
        for x in ids if isinstance(ids, list) else []:
            try: i = int(x) - 1
            except (TypeError, ValueError): continue
            if 0 <= i < len(self.names) and self.names[i] not in out: out.append(self.names[i])
        return out[:4]

    @property
    def title_txt(self):
        return "\n".join(f"{i + 1}. {n}" for i, n in enumerate(self.names))

    def search(self, query, k=12, min_score=0.0):
        """Rank chunks with BM25 plus exact-phrase, heading and query-coverage signals.

        BM25 remains the primary retrieval engine. The additional signals help
        short student questions (especially multilingual questions) prefer the
        correct procedure over a document that merely repeats generic words.
        """
        query_text = query if isinstance(query, str) else ""
        weights = S.expand(query) if isinstance(query, str) else (query or {})
        base = self.bm.search(weights, k=max(k * 5, 40), min_score=min_score)
        if not base:
            return []

        q_terms = list(dict.fromkeys(S.terms(query_text))) if query_text else list(weights)
        q_terms = [t for t in q_terms if not re.fullmatch(r"\d+", t)]
        q_phrase = " ".join(q_terms)
        ranked = []
        for score, index in base:
            doc = self.docs[index]
            heading = S.terms(f"{doc.get('title', '')} {doc.get('section', '')}")
            body = doc.get("tok") or S.terms(doc.get("text", ""))
            body_set, heading_set = set(body), set(heading)
            if q_terms:
                matched = [term for term in q_terms if term in body_set]
                heading_hits = sum(1 for term in q_terms if term in heading_set)
                # Also reward translated glossary terms found in the title/section.
                # Their weights are lower than original-query tokens to avoid over-expansion.
                alias_heading = sum(min(float(weight), 0.9) for term, weight in weights.items()
                                    if float(weight) < 1.0 and term in heading_set)
                coverage = len(matched) / len(q_terms)
                # Small but useful coverage lift; title/section matches carry more intent.
                score += 1.7 * coverage + 1.25 * heading_hits + 1.1 * alias_heading
            if query_text:
                # Boost a contiguous phrase only when it appears in the source chunk or heading.
                normalized_query = " ".join(q_terms)
                normalized_heading = " ".join(heading)
                normalized_body = " ".join(body)
                if len(normalized_query) >= 5 and normalized_query in normalized_heading:
                    score += 3.2
                elif len(normalized_query) >= 7 and normalized_query in normalized_body:
                    score += 1.4
            # Narrow multilingual intent boosts prevent generic words (e.g. visa/registration)
            # from outranking the exact procedure the student asked for.
            intents = glossary.intent_hints(query_text) if query_text else set()
            name_l = doc.get("name", "").casefold()
            if "visa_extension" in intents:
                if "продление визы" in name_l: score += 12.0
                elif "миграционный учёт после приезда" in name_l: score -= 5.0
            if "dorm_price" in intents:
                if "сколько стоит проживание" in name_l or "current prices confirmed" in name_l: score += 10.0
                elif "смена комнаты" in name_l or "условия и типы комнат" in name_l: score -= 3.0
            if "lost_passport" in intents:
                if "потеря паспорта" in name_l: score += 12.0
                elif "миграционный учёт после приезда" in name_l: score -= 5.0
            if "account_activation" in intents and "активировать еуз" in name_l: score += 5.0
            if "fingerprint" in intents and "дактилоскоп" in name_l: score += 5.0
            if "medical_exam" in intents and "медосмотр" in name_l: score += 5.0
            if "student_certificate" in intents and ("справк" in name_l or "статус" in name_l or "e639" in name_l): score += 5.0
            if "student_office" in intents and ("студенческ" in name_l or "e639" in name_l): score += 5.0
            if "dorm_rules" in intents and ("правил" in name_l and "прожив" in name_l or "заселен" in name_l): score += 4.0
            # Exact building identifiers are high-value lookup keys.
            for building in re.findall(r"\b\d+\.\d+(?:\.\d+)?\b", str(query_text).replace(",", ".")):
                if building in doc.get("text", "") or building in doc.get("name", ""):
                    score += 6.0
            ranked.append((score, index))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        return [(score, self.docs[index]) for score, index in ranked[:k]]

    def pinned(self):
        return [d for d in self.docs if any(p in d["name"].lower() for p in C.PINNED_DOCS)]

    def context(self, queries, k=None, prefer=()):
        """Hybrid retrieval: RRF over several query variants + document boosts. Returns list of docs (ordered)."""
        k = k or C.TOP_K
        queries = [queries] if isinstance(queries, str) else [x for x in queries if x and str(x).strip()]
        # Each query is already expanded by S.expand() in search(). Appending every
        # glossary phrase as another full query used to overweight broad concepts
        # (e.g. "visa" could pull price documents into an extension question).
        seen_queries, unique_queries = set(), []
        for query in queries:
            key = " ".join(S.terms(query))
            if key and key not in seen_queries:
                seen_queries.add(key)
                unique_queries.append(str(query).strip())
        queries = unique_queries[:12]
        with self.lock:
            if self.total <= C.FULL_CONTEXT_CHARS:
                ranked = [d for _, d in self.search(" ".join(queries), k=len(self.docs))]
                return ranked + [d for d in self.docs if d not in ranked]
            fused = defaultdict(float); best = {}
            for q_index, qq in enumerate(queries):
                query_weight = 1.25 if q_index == len(queries) - 1 else 1.0
                for rank, (score, d) in enumerate(self.search(qq, k=18)):
                    # Reciprocal-rank fusion is robust across query languages; the
                    # small score term preserves stronger within-query relevance.
                    fused[id(d)] += query_weight / (50 + rank + 1)
                    best[id(d)] = max(best.get(id(d), 0), score)
            idx = {id(d): d for d in self.docs}
            qjoin = " ".join(str(x) for x in queries).lower()
            # Hard boost: dormitory administrator / building contacts
            dorm_admin_q = bool(re.search(
                r"админ|admin|дежурн|корпус\s*\d|building\s*\d|6\.1|6\.2|7\.1|7\.2|8\.1|8\.2|"
                r"телефон\s*корпус|phone.*building|dorm.*admin|hostel.*admin|管理员",
                qjoin, re.I))
            for d in idx.values():
                nm = (d["name"] + " " + d["text"][:120]).lower()
                if re.search(r"confirmed|staff.verified", nm): fused[id(d)] *= 1.35
                if d["name"] in prefer: fused[id(d)] += 0.07
                if dorm_admin_q and re.search(r"администратор.*корпус|корпусов_и_контакт", nm):
                    fused[id(d)] += 0.55
                # Building number exact hit inside the chunk text
                for bn in re.findall(r"\b\d+\.\d+\b", qjoin.replace(",", ".")):
                    if bn in (d.get("text") or "").lower() or bn in nm:
                        fused[id(d)] += 0.35
            want_pin = bool(re.search(r"\b(цен|стоим|оплат|срок|штраф|страхов|дмс|медосмотр|дактил|виз|регистрац|price|cost|fee|pay|deadline|insurance|visa|medical|fingerprint|تكلف|سعر|رسوم|دفع|موعد|تأمين|تامين|فيزا|تأشير|فحص|بصم|费|价|签证|体检|指纹|保险)", " ".join(queries), re.I))
            pins = sorted((d for d in self.pinned() if want_pin or id(d) in fused), key=lambda d: -fused.get(id(d), 0))[:3 if want_pin else 2]
            top, per, size = [], Counter(), 0
            for d in sorted(idx.values(), key=lambda d: fused.get(id(d), 0), reverse=True):
                if fused.get(id(d), 0) <= 0: break
                if d in pins or per[d["name"]] >= 3: continue
                if size + len(d["text"]) > CTX_CHARS and len(top) >= 5: break
                top.append(d); per[d["name"]] += 1; size += len(d["text"])
                if len(top) >= max(5, k - len(pins)): break
            # add a neighbouring section of the best doc (context for multi-step procedures)
            if top:
                best_doc = top[0]
                sib = self.by_name.get(best_doc["name"], [])
                for d in sib:
                    if d not in top and size + len(d["text"]) <= CTX_CHARS and len(top) < k + 2:
                        top.append(d); size += len(d["text"])
                        if len([x for x in top if x["name"] == best_doc["name"]]) >= 3: break
            return top + pins

    def whole(self, names, limit=10000):
        out, size = [], 0
        for d in self.docs:
            if d["name"] in names and size + len(d["text"]) <= limit: out.append(d); size += len(d["text"])
        return out


kb = KB()
