"""Number to words for voice announcements (RU / EN)."""

RU_0_19 = ["ноль", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять", "десять", "одиннадцать", "двенадцать",
           "тринадцать", "четырнадцать", "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать"]
RU_TENS = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто"]
RU_HUND = ["", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот"]


def _ru_below_1000(n, fem=False):
    out = []
    h, r = divmod(n, 100)
    if h: out.append(RU_HUND[h])
    if r >= 20:
        t, u = divmod(r, 10)
        out.append(RU_TENS[t])
        if u: out.append("одна" if fem and u == 1 else ("две" if fem and u == 2 else RU_0_19[u]))
    elif r:
        out.append(("одна" if fem and r == 1 else "две" if fem and r == 2 else RU_0_19[r]))
    return " ".join(out)


def ru_num(n):
    n = int(n)
    if n < 0: return "минус " + ru_num(-n)
    if n < 1000: return _ru_below_1000(n)
    th, rest = divmod(n, 1000)
    if th >= 1000: return " ".join(str(n))   # extremely large: let the voice read digits
    word = _ru_below_1000(th, fem=True) or ""
    last2 = th % 100
    if 11 <= last2 <= 14: suf = "тысяч"
    elif th % 10 == 1: suf = "тысяча"
    elif th % 10 in (2, 3, 4): suf = "тысячи"
    else: suf = "тысяч"
    out = (word + " " + suf).strip()
    if rest: out += " " + _ru_below_1000(rest)
    return out


EN_0_19 = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
           "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
EN_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def en_num(n):
    n = int(n)
    if n < 0: return "minus " + en_num(-n)
    if n < 20: return EN_0_19[n]
    if n < 100:
        t, u = divmod(n, 10)
        return EN_TENS[t] + ("-" + EN_0_19[u] if u else "")
    if n < 1000:
        h, r = divmod(n, 100)
        return EN_0_19[h] + " hundred" + (" " + en_num(r) if r else "")
    if n < 10 ** 6:
        th, r = divmod(n, 1000)
        return en_num(th) + " thousand" + (" " + en_num(r) if r else "")
    return " ".join(str(n))
