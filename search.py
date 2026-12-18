"""Text search primitives: tokenizer, stemmers (Russian, English, Arabic), BM25 index, fuzzy matching.

The knowledge base is in Russian while students ask in many languages, so the query is expanded with the
multilingual glossary (RU official terms) before it reaches BM25. Everything here is pure Python and
fast (thousands of chunks in a few milliseconds).
"""
import math, re, unicodedata
from collections import Counter

STOP = set("""a an the and or of to in on at for with by from is are was were be been do does did can could should will would shall may might
i me my we you your it this that these those how what when where why who which hello hi hey thanks thank please about as if not no yes
there their them they he she his her our us have has had get got need want know tell says said also just any some more most very much many
как что где когда почему кто какой какая какие мне мой моя мои мы вы ты он она оно они и в на с по для от до из за к у о об ли не да нет что-то это этот эта эти
нужно можно надо привет здравствуйте спасибо пожалуйста быть был была были есть его её ее их ещё еще очень также или а но же бы уже
من في على الى إلى عن مع هذا هذه ذلك التي الذي هناك هل كيف متى اين أين لماذا ما ان أن كان كانت يكون لا نعم من فضلك شكرا مرحبا
的 了 是 我 你 他 她 它 们 这 那 有 在 和 与 或 就 都 也 不 吗 呢 吧 啊 请问 什么 怎么 如何 为什么 哪里 可以 需要 吗？""".split())

RU_VOWELS = set("аеиоуыэюя")
EN_VOWELS = set("aeiouy")


def _rx_split(s):
    """Split text into Unicode words, keeping decimal building numbers intact.

    The previous Arabic range included punctuation (for example U+061F Arabic
    question mark), which made ``تأشيرة؟`` a different token from ``تأشيرة``.
    Unicode categories avoid that class of retrieval failures.
    """
    out = []
    normalized = unicodedata.normalize("NFKC", str(s or ""))
    pattern = re.compile(r"\d+\.\d+(?:\.\d+)?|[^\W_]+", re.UNICODE)
    for match in pattern.finditer(normalized):
        token = match.group(0)
        if token and all(unicodedata.category(ch)[0] in ("L", "N", "M") or ch == "." for ch in token):
            out.append(token)
    return out


# ------------------------------------------------------------------ Russian stemmer (Snowball-like)
def _ru_region(w, start=0):
    for i in range(start, len(w)):
        if w[i] in RU_VOWELS:
            return i + 1
    return len(w)


def ru_stem(w):
    w = w.replace("ё", "е")
    rv = _ru_region(w)
    r1 = _ru_region(w, _ru_region(w) + 1)
    r2 = _ru_region(w, _ru_region(w, r1) + 1)
    head, tail = w[:rv], w[rv:]
    if not tail: return w
    # step 1: perfective gerund / adjective / verb / noun
    done = False
    for suf in ("ившись", "ывшись", "вшись", "ивши", "ывши", "ив", "ыв", "вши", "вш", "ем", "нн", "в"):
        if tail.endswith(suf):
            pass
    m = re.search(r"(ившись|ывшись|вшись|ивши|ывши|вши|ив|ыв|в|вш)(?=$)", tail)
    if m:
        tail = tail[:m.start()]; done = True
    if not done:
        m = re.search(r"(ее|ие|ые|ое|ими|ыми|ей|ий|ый|ой|ем|им|ым|ом|его|ого|ему|ому|их|ых|ую|юю|ая|яя|ою|ею)$", tail)
        if m:
            tail = tail[:m.start()]
        else:
            m = re.search(r"(уем|уй|уя|ует|уют|уете|ую|ить|ыть|ишь|ит|ыт|ует|ует|ять|ует|уете|уть|ите|ыть|ит|ыть|ыл|ыла|ыли|ыло|ить|ыть|ила|или|ило|ули|уля|ут|ют|ует|ыть)$", tail)
            if m:
                tail = tail[:m.start()]
            else:
                m = re.search(r"(а|ев|ов|ие|ье|е|иями|ями|ами|еи|ии|и|ией|ей|ой|ий|й|иям|ям|ием|ем|ам|ом|о|у|ах|иях|ях|ы|ь|ию|ью|ю|ия|ья|я)$", tail)
                if m:
                    tail = tail[:m.start()]
    # step 2
    m = re.search(r"(ость|ост)$", tail)
    if m: tail = tail[:m.start()]
    # step 3
    m = re.search(r"(ейше?|нн)$", tail)
    if m:
        tail = tail[:m.start()] + ("н" if m.group(1) == "нн" else "")
    # step 4
    m = re.search(r"ь$", tail)
    if m: tail = tail[:m.start()]
    return head + tail


# ------------------------------------------------------------------ English Porter stemmer (1980)
def en_stem(w):
    w = w.lower()
    if len(w) <= 2 or w in STOP: return w

    def cons(s, i):
        c = s[i]
        if c in EN_VOWELS: return False
        if c == "y": return i == 0 or not cons(s, i - 1)
        return True

    def measure(s):
        n = i = 0
        L = len(s)
        while i < L and cons(s, i): i += 1
        while i < L:
            while i < L and not cons(s, i): i += 1
            if i >= L: break
            n += 1
            while i < L and cons(s, i): i += 1
        return n

    def vowel_in(s):
        return any(not cons(s, i) for i in range(len(s)))

    def dbl(s, i):
        return i >= 1 and s[i] == s[i - 1] and cons(s, i)

    def cvc(s, i):
        if i < 2 or not cons(s, i) or cons(s, i - 1) or not cons(s, i - 2): return False
        return s[i] not in "wxy"

    def step(suf, to, need):
        nonlocal w
        if w.endswith(suf):
            st = w[:-len(suf)]
            if measure(st) > need:
                w = st + to

    # step 1a
    if w.endswith("sses"): w = w[:-2]
    elif w.endswith("ies"): w = w[:-2]
    elif w.endswith("ss"): pass
    elif w.endswith("s"): w = w[:-1]
    # step 1b
    flag = False
    if w.endswith("eed"):
        if measure(w[:-3]) > 0: w = w[:-1]
    elif w.endswith("ed") and vowel_in(w[:-2]):
        w = w[:-2]; flag = True
    elif w.endswith("ing") and vowel_in(w[:-3]):
        w = w[:-3]; flag = True
    if flag:
        if w.endswith(("at", "bl", "iz")): w += "e"
        elif len(w) >= 2 and dbl(w, len(w) - 1) and w[-1] not in "lsz": w = w[:-1]
        elif measure(w) == 1 and cvc(w, len(w) - 1): w += "e"
    # step 1c
    if w.endswith("y") and vowel_in(w[:-1]): w = w[:-1] + "i"
    # step 2
    for suf, to in (("ational", "ate"), ("tional", "tion"), ("enci", "ence"), ("anci", "ance"), ("izer", "ize"), ("bli", "ble"),
                    ("alli", "al"), ("entli", "ent"), ("eli", "e"), ("ousli", "ous"), ("ization", "ize"), ("ation", "ate"),
                    ("ator", "ate"), ("alism", "al"), ("iveness", "ive"), ("fulness", "ful"), ("ousness", "ous"), ("aliti", "al"),
                    ("iviti", "ive"), ("biliti", "ble"), ("logi", "log")):
        if w.endswith(suf):
            step(suf, to, 0); break
    # step 3
    for suf, to in (("icate", "ic"), ("ative", ""), ("alize", "al"), ("iciti", "ic"), ("ical", "ic"), ("ful", ""), ("ness", "")):
        if w.endswith(suf):
            step(suf, to, 0); break
    # step 4
    for suf in ("al", "ance", "ence", "er", "ic", "able", "ible", "ant", "ement", "ment", "ent", "ion", "ou", "ism", "ate", "iti", "ous", "ive", "ize"):
        if w.endswith(suf):
            st = w[:-len(suf)]
            if suf == "ion" and (not st or st[-1] not in "st"): break
            if measure(st) > 1: w = st
            break
    # step 5
    if w.endswith("e"):
        st = w[:-1]
        a = measure(st)
        if a > 1 or (a == 1 and not cvc(st, len(st) - 1)): w = st
    if w.endswith("ll") and measure(w) > 1: w = w[:-1]
    return w


# ------------------------------------------------------------------ Arabic
_AR_DIACR = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u0640]")
_AR_PRE = ("وال", "بال", "كال", "فال", "لل", "ال", "وال", "و", "ف", "ب", "ك", "ل")
_AR_SUF = ("هما", "هما", "كما", "كن", "كم", "هما", "ين", "ون", "ات", "ان", "ها", "هم", "هن", "نا", "ية", "يه", "يه", "ه", "ي", "ك", "ت", "ا", "ة")


def ar_norm(s):
    s = _AR_DIACR.sub("", s.lower())
    s = re.sub("[أإآٱ]", "ا", s).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    return s


def ar_stem(w):
    w = ar_norm(w)
    if len(w) <= 3: return w
    for p in _AR_PRE:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]; break
    for s in _AR_SUF:
        if w.endswith(s) and len(w) - len(s) >= 3:
            w = w[:-len(s)]; break
    return w


def stem(w):
    if re.search(r"[\u0400-\u04ff]", w): return ru_stem(w)
    if re.search(r"[\u0600-\u06ff]", w): return ar_stem(w)
    if re.fullmatch(r"[a-z\u00c0-\u024f]+", w): return en_stem(w)
    return w


def terms(text):
    """Normalize and stem multilingual text into retrieval tokens.

    Decimal building numbers (6.1 / 7.2 / 1.10) remain whole tokens. Chinese
    receives overlapping bigrams; Arabic punctuation and diacritics are removed.
    """
    s = unicodedata.normalize("NFKC", str(text or "")).casefold()
    s = re.sub(r"[\u064b-\u065f\u0670\u06d6-\u06dc\u0640]", "", s)
    s = re.sub("[أإآٱ]", "ا", s).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    s = s.replace("ё", "е")
    # Normalize separators in building codes only; don't join ordinary hyphenated words.
    s = re.sub(r"(?<=\d)[,\-/](?=\d)", ".", s)
    out = []
    for word in _rx_split(s):
        if re.fullmatch(r"\d+\.\d+(?:\.\d+)?", word):
            out.append(word)
            out.append(word.split(".")[0])
            continue
        # A CJK run is kept as a phrase and split into overlapping bigrams.
        if re.fullmatch(r"[\u3400-\u4dbf\u4e00-\u9fff]+", word):
            if len(word) == 1:
                out.append(word)
            else:
                out.append(word)
                out.extend(word[i:i + 2] for i in range(len(word) - 1))
            continue
        if word in STOP or len(word) < 2:
            continue
        out.append(stem(word))
    return [t for t in out if t and t not in STOP]


def expand(text):
    """Weighted query terms: exact query terms first, glossary aliases second."""
    weights = {}
    original = terms(text)
    for token in original:
        weights[token] = max(weights.get(token, 0), 1.25)
    # Explicit building numbers must dominate generic vocabulary.
    for match in re.finditer(r"\b(\d+\.\d+(?:\.\d+)?)\b", str(text or "").lower().replace(",", ".").replace("-", ".")):
        building = match.group(1)
        weights[building] = max(weights.get(building, 0), 4.0)
        weights["корпус"] = max(weights.get("корпус", 0), 1.8)
        weights["корпус" + building] = max(weights.get("корпус" + building, 0), 3.0)
    try:
        import glossary
        aliases = glossary.expand_parts(text)
        for part in aliases:
            for token in terms(part):
                weights[token] = max(weights.get(token, 0), 0.72)
    except Exception:
        pass
    return weights


# ------------------------------------------------------------------ fuzzy vocabulary
class Fuzzy:
    """Small multilingual typo index for Latin, Cyrillic and Arabic terms.

    Candidate generation uses character n-grams; final matching uses bounded
    Damerau-Levenshtein distance so adjacent transpositions are accepted too.
    Short terms are deliberately excluded to avoid noisy corrections.
    """
    _WORD = re.compile(r"^[a-z\u00c0-\u024f\u0400-\u04ff\u0600-\u06ff]+$", re.I)

    def __init__(self, vocab):
        self.grams = {}
        self.vocab = set(vocab)
        for word in self.vocab:
            if len(word) < 4 or not self._WORD.fullmatch(word):
                continue
            for gram in self._grams(word):
                self.grams.setdefault(gram, set()).add(word)

    @staticmethod
    def _grams(word):
        # Trigrams work well for long words; bigrams retain candidates for 4-5 chars.
        n = 2 if len(word) <= 5 else 3
        padded = "  " + word + "  "
        return {padded[i:i + n] for i in range(len(padded) - n + 1)}

    @staticmethod
    def _distance(a, b, limit):
        """Damerau-Levenshtein distance, stopped as soon as limit is exceeded."""
        if a == b:
            return 0
        if abs(len(a) - len(b)) > limit:
            return limit + 1
        prev2 = None
        prev = list(range(len(b) + 1))
        for i, ca in enumerate(a, 1):
            cur = [i]
            row_min = i
            for j, cb in enumerate(b, 1):
                cost = 0 if ca == cb else 1
                value = min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost)
                if prev2 is not None and i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                    value = min(value, prev2[j - 2] + 1)
                cur.append(value)
                row_min = min(row_min, value)
            if row_min > limit:
                return limit + 1
            prev2, prev = prev, cur
        return prev[-1]

    def near(self, word):
        word = str(word or "")
        if word in self.vocab or len(word) < 4 or not self._WORD.fullmatch(word):
            return []
        candidates = Counter()
        for gram in self._grams(word):
            for candidate in self.grams.get(gram, ()):
                if abs(len(candidate) - len(word)) <= (1 if len(word) < 8 else 2):
                    candidates[candidate] += 1
        limit = 1 if len(word) < 8 else 2
        ranked = []
        for candidate, overlap in candidates.most_common(48):
            if overlap < 2:
                continue
            distance = self._distance(word, candidate, limit)
            if distance <= limit:
                ranked.append((distance, -overlap, candidate))
        ranked.sort()
        return [candidate for _, _, candidate in ranked[:3]]


def _ed1(a, b):
    """Compatibility helper: true when Damerau-Levenshtein distance is <= 1."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    return Fuzzy._distance(a, b, 1) <= 1


# ------------------------------------------------------------------ BM25
class BM25:
    def __init__(self, k1=1.4, b=0.7):
        self.docs = []      # list of token lists
        self.df = Counter()
        self.len = []
        self.avg = 1
        self.k1, self.b = k1, b
        self.fuzzy = None
        self.tfs = []

    def build(self, docs):
        self.docs = docs
        self.tfs = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avg = (sum(self.len) / len(docs)) if docs else 1
        df = Counter()
        for ts in self.tfs:
            df.update(ts.keys())
        self.df = df
        self.fuzzy = Fuzzy([t for t, n in df.items() if n >= 1])
        return self

    def search(self, weights, k=20, min_score=0.0):
        """weights: term -> weight (as from expand()). Returns [(score, doc_index)]."""
        if not weights or not self.docs: return []
        N = len(self.docs)
        w = dict(weights)
        # Fuzzy expansion is for misspelled / out-of-vocabulary words only.
        # Expanding an already exact term creates avoidable semantic noise (for
        # example, an exact identity/document word can drag in nearby vocabulary).
        for t in list(w):
            if self.df.get(t, 0):
                continue
            for v in self.fuzzy.near(t) if self.fuzzy else []:
                w.setdefault(v, 0.55)
        scores = [0.0] * N
        for t, wt in w.items():
            df = self.df.get(t)
            if not df: continue
            idf = math.log(1 + (N - df + 0.5) / (df + 0.5))
            for i, tf in enumerate(self.tfs):
                f = tf.get(t)
                if not f: continue
                scores[i] += wt * idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        res = [(s, i) for i, s in enumerate(scores) if s >= min_score and s > 0]
        res.sort(key=lambda x: -x[0])
        return res[:k]


def tokens_key(text):
    return " ".join(sorted(set(terms(text))))


def similarity(a_terms, b_terms):
    """Cosine similarity of two term multisets (dict term->count)."""
    if not a_terms or not b_terms: return 0.0
    common = set(a_terms) & set(b_terms)
    if not common: return 0.0
    dot = sum(a_terms[t] * b_terms[t] for t in common)
    na = math.sqrt(sum(v * v for v in a_terms.values()))
    nb = math.sqrt(sum(v * v for v in b_terms.values()))
    return dot / (na * nb) if na and nb else 0.0
