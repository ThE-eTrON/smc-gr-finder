"""
Built-in AI for the SMC GR Finder.

© 2026 Asterisk Technologies. All rights reserved.

Learns only from this school's own data and runs on this laptop — nothing is sent to the internet.

  RecordModel   learns from all student records:
                  * normal admission age for every standard (robust statistics: median + MAD)
                  * which admission year each GR-number range belongs to (nearest-neighbour model)
                  * the usual spelling of places, castes and religions (fuzzy matching)
                  * which people are already in the register (possible duplicate people)
  Behaviour     learns from the activity log how each user normally works
                  * usual working hours, usual amount of changes per day
  parse_query   understands simple sentences in search: "std 8 admitted 1993 from visnagar"
"""
import bisect
import collections
import difflib
import re
import statistics
import time

SPELL_FIELDS = ("birthplace", "subcast", "religion")
Z_LIMIT = {"low": 5.0, "normal": 3.5, "high": 2.5}          # how far from normal before we flag
GR_FACTOR = {"low": 1.5, "normal": 1.0, "high": 0.7}
HOUR_P = {"low": 0.01, "normal": 0.03, "high": 0.06}
SPIKE_Z = {"low": 5.0, "normal": 3.5, "high": 2.5}


def key(v):
    """'  Visnagar` ' -> 'visnagar' (compare spellings without case / punctuation)."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", str(v or "").lower())).strip()


def title(k):
    return " ".join(w.capitalize() for w in k.split())


FILLER = {"ta", "taluka", "tal", "tq", "dist", "di", "ji", "jilla", "po", "at", "post", "dt", "district"}


def _ratio(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def same_word(a, b):
    """True when two spellings are the same word with a typo — compared word by word, so
    'Kansa ta Visnagar' and 'Kamana ta Visnagar' (different villages) are NOT treated as the same."""
    ta = [w for w in a.split() if w not in FILLER]
    tb = [w for w in b.split() if w not in FILLER]
    ja, jb = "".join(ta), "".join(tb)
    if not ja or not jb:
        return False
    if ja == jb:
        return True
    if len(ta) == len(tb):
        sims = [_ratio(x, y) for x, y in zip(ta, tb)]
        return sims[0] >= 0.8 and min(sims) >= 0.75 and _ratio(ja, jb) >= 0.84
    return _ratio(ja, jb) >= 0.9          # 'jainbania' vs 'jain bania'


def robust_stats(values):
    vals = sorted(values)
    n = len(vals)
    med = statistics.median(vals)
    mad = statistics.median([abs(v - med) for v in vals]) or 0.5
    return dict(n=n, median=med, mad=mad, lo=vals[int(n * 0.05)], hi=vals[min(n - 1, int(n * 0.95))])


class RecordModel:
    def __init__(self, rows, parse_date, sensitivity="normal"):
        self.built = time.time()
        self.n = len(rows)
        self.sens = sensitivity if sensitivity in Z_LIMIT else "normal"
        self.parse = parse_date
        self.rows = rows
        ages = collections.defaultdict(list)
        gr = []
        self.vocab = {f: collections.Counter() for f in SPELL_FIELDS}
        self.raw = {f: collections.defaultdict(collections.Counter) for f in SPELL_FIELDS}
        self.people = collections.defaultdict(list)
        self.names = collections.Counter()
        for r in rows:
            dob, doa = parse_date(r["dob"]), parse_date(r["doa"])
            si = (r["standard_in"] or "").strip()
            if dob and doa and si:
                a = (doa - dob).days / 365.25
                if 2 <= a <= 30:
                    ages[si].append(a)
            g = (r["grno"] or "").strip()
            if g.isdigit() and doa:
                gr.append((int(g), doa.year))
            for f in SPELL_FIELDS:
                k = key(r[f])
                if k:
                    self.vocab[f][k] += 1
                    self.raw[f][k][r[f]] += 1
            fn, sn = key(r["firstname"]), key(r["surname"])
            if fn and sn:
                self.people[(fn, sn)].append(r)
            for w in f"{fn} {sn} {key(r['lastname'])}".split():
                self.names[w] += 1
        self.age = {s: robust_stats(v) for s, v in ages.items() if len(v) >= 20}
        gr.sort()
        self.gr = gr
        self.gr_keys = [g for g, _ in gr]
        self._clusters = {}
        self._name_pool = [w for w, c in self.names.most_common(6000) if c >= 2 and len(w) >= 3]

    # ---------------------------------------------------------------- single-record checks
    def age_issue(self, std, dob, doa):
        st = self.age.get(std)
        if not (st and dob and doa):
            return None
        age = (doa - dob).days / 365.25
        z = 0.6745 * (age - st["median"]) / st["mad"]
        if abs(z) > Z_LIMIT[self.sens]:
            return abs(z), (f"Admitted to Std {std} at age {age:.1f} — unusual for this school "
                            f"(most were {st['lo']:.0f}–{st['hi']:.0f})")
        return None

    def gr_year_issue(self, grno, doa):
        g = str(grno or "").strip()
        if not g.isdigit() or not doa or len(self.gr) < 50:
            return None
        g = int(g)
        if g < self.gr_keys[0] or g > self.gr_keys[-1]:
            return None                                   # new numbers beyond the register are normal
        i = bisect.bisect_left(self.gr_keys, g)
        years = sorted(y for _, y in self.gr[max(0, i - 10): i + 10])
        med = statistics.median(years)
        spread = years[-3] - years[2] if len(years) > 6 else 3
        limit = max(4, 2 * spread) * GR_FACTOR[self.sens]
        diff = abs(doa.year - med)
        if diff > limit:
            return diff / max(limit, 1), (f"GR {g} normally belongs to students admitted around {med:.0f}, "
                                          f"but this one says {doa.year}")
        return None

    def duplicate_people(self, rec, exclude_id=None):
        fn, sn = key(rec.get("firstname")), key(rec.get("surname"))
        out = []
        for r in self.people.get((fn, sn), []):
            if exclude_id is not None and r["id"] == exclude_id:
                continue
            if (r["grno"] or "").strip() == str(rec.get("grno") or "").strip():
                continue
            same_dob = rec.get("dob") and self.parse(rec.get("dob")) and self.parse(rec.get("dob")) == self.parse(r["dob"])
            fsim = difflib.SequenceMatcher(None, key(rec.get("lastname")), key(r["lastname"])).ratio() \
                if rec.get("lastname") and r["lastname"] else 0
            if same_dob or fsim >= 0.85:
                why = "same birth date" if same_dob else "same father's name"
                out.append((r, why))
        return out

    def spelling(self, field, value):
        k = key(value)
        if not k or len(k) < 4:
            return None
        n_k = self.vocab[field][k]
        if n_k >= 50:                      # a well-established spelling
            return None
        # suggest only a spelling that is used far more often (misspellings also repeat a few times)
        pool = [c for c, n in self.vocab[field].most_common(400) if n >= max(5, 10 * n_k) and c != k]
        m = [c for c in difflib.get_close_matches(k, pool, n=5, cutoff=0.75) if same_word(k, c)]
        return title(m[0]) if m else None

    def is_place(self, text):
        return self.vocab["birthplace"].get(key(text), 0) >= 2

    def hints(self, rec, exclude_id=None, include_spelling=True):
        """AI notes about one record. Never blocks saving — just helps."""
        out = []
        if include_spelling:
            for f in SPELL_FIELDS:
                s = self.spelling(f, rec.get(f))
                if s:
                    out.append(dict(field=f, kind="spelling", msg=f"Did you mean '{s}'?", value=s))
        dob, doa = self.parse(rec.get("dob")), self.parse(rec.get("doa"))
        a = self.age_issue(rec.get("standard_in"), dob, doa)
        if a:
            out.append(dict(field="doa", kind="anomaly", msg=a[1], score=a[0]))
        gy = self.gr_year_issue(rec.get("grno"), doa)
        if gy:
            out.append(dict(field="grno", kind="anomaly", msg=gy[1], score=gy[0]))
        for r, why in self.duplicate_people(rec, exclude_id)[:3]:
            out.append(dict(field="firstname", kind="duplicate", id=r["id"],
                            msg=f"May already be in the register as GR {r['grno']} "
                                f"({title(key(r['firstname']))} {title(key(r['surname']))}, {why})"))
        return out

    # ---------------------------------------------------------------- whole-register scans
    def anomalies(self, limit=200):
        out = []
        for r in self.rows:
            dob, doa = self.parse(r["dob"]), self.parse(r["doa"])
            for res, kind in ((self.age_issue((r["standard_in"] or "").strip(), dob, doa), "Unusual age"),
                              (self.gr_year_issue(r["grno"], doa), "GR vs year")):
                if res:
                    out.append(dict(r=r, score=res[0], msg=res[1], kind=kind))
        out.sort(key=lambda x: -x["score"])
        return out[:limit], len(out)

    def duplicate_groups(self, limit=150):
        groups = []
        for (fn, sn), lst in self.people.items():
            if len(lst) < 2:
                continue
            for i, a in enumerate(lst):
                for b in lst[i + 1:]:
                    if (a["grno"] or "").strip() == (b["grno"] or "").strip():
                        continue
                    da, dbb = self.parse(a["dob"]), self.parse(b["dob"])
                    same_dob = da and da == dbb
                    fsim = difflib.SequenceMatcher(None, key(a["lastname"]), key(b["lastname"])).ratio()
                    if same_dob and fsim >= 0.6 or fsim >= 0.95 and (not da or not dbb or abs((da - dbb).days) < 400):
                        groups.append(dict(a=a, b=b, why="same birth date" if same_dob else "same father's name",
                                           score=(2 if same_dob else 1) + fsim))
        groups.sort(key=lambda x: -x["score"])
        return groups[:limit], len(groups)

    def clusters(self, field, limit=40):
        """Groups of spellings that are probably the same word, e.g. Visnagar / visngar / visanagar."""
        if field in self._clusters:
            return self._clusters[field]
        counts = self.vocab[field]
        keys = [k for k, _ in counts.most_common()]
        assigned, out = set(), []
        for canon in [k for k in keys if counts[k] >= 3][:200]:
            if canon in assigned or len(canon) < 4:
                continue
            pool = [k for k in keys if k not in assigned and k != canon and counts[k] < counts[canon]
                    and abs(len(k) - len(canon)) <= 3]
            variants = [v for v in difflib.get_close_matches(canon, pool, n=60, cutoff=0.75)
                        if (counts[v] * 2 <= counts[canon] or counts[v] < 5) and same_word(canon, v)]
            if variants:
                assigned.update(variants)
                assigned.add(canon)
                out.append(dict(canon=title(canon), canon_n=counts[canon],
                                canon_raws=sorted(self.raw[field][canon]),
                                variants=[(v, counts[v]) for v in variants],
                                variant_raws=[(raw, n) for v in variants
                                              for raw, n in self.raw[field][v].most_common()],
                                fix_n=sum(counts[v] for v in variants)))
        out.sort(key=lambda c: -c["fix_n"])
        self._clusters[field] = out[:limit]
        return self._clusters[field]

    def age_table(self):
        order = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
        return [(s, self.age[s]) for s in order if s in self.age]

    def gr_guide(self, steps=8):
        if not self.gr:
            return []
        out = []
        for i in range(0, len(self.gr), max(1, len(self.gr) // steps)):
            g, _ = self.gr[i]
            years = [y for _, y in self.gr[max(0, i - 15): i + 15]]
            out.append((g, int(statistics.median(years))))
        return out

    def did_you_mean(self, text):
        words = text.lower().split()
        changed, out = False, []
        for w in words:
            if w.isdigit() or self.names.get(w) or len(w) < 3:
                out.append(w)
                continue
            m = difflib.get_close_matches(w, self._name_pool, n=1, cutoff=0.75)
            if m:
                out.append(m[0])
                changed = True
            else:
                out.append(w)
        return " ".join(out) if changed else None


# ---------------------------------------------------------------- user behaviour
def hour_unusual(past_hours, hour, sens="normal"):
    """past_hours: hours (0-23) of this user's earlier logins / changes."""
    n = len(past_hours)
    if n < 15:   # not enough history yet: use common sense
        return f"at {hour:02d}:00 — outside normal school hours" if hour < 6 or hour >= 22 else None
    c = collections.Counter(past_hours)
    window = sum(c[(hour + d) % 24] for d in (-1, 0, 1))
    p = (window + 0.5) / (n + 12)
    if p < HOUR_P.get(sens, 0.03):
        return f"at {hour:02d}:00 — this user normally works {usual_hours(past_hours)}"
    return None


def usual_hours(hours):
    if not hours:
        return "—"
    c = collections.Counter(hours)
    top = sorted(h for h, _ in c.most_common(4))
    return f"between {top[0]:02d}:00 and {top[-1] + 1:02d}:00"


def activity_spike(past_daily, today, sens="normal"):
    """past_daily: number of changes on each earlier active day."""
    if today < 15:
        return None
    if len(past_daily) < 5:
        return f"{today} changes today (no normal pattern learned yet)" if today >= 60 else None
    mean = statistics.mean(past_daily)
    sd = max(statistics.pstdev(past_daily), 2.0)
    if (today - mean) / sd > SPIKE_Z.get(sens, 3.5):
        return f"{today} changes today — this user normally makes about {mean:.0f} a day"
    return None


# ---------------------------------------------------------------- smart search
def parse_query(text, norm_std, is_place=lambda s: False):
    """'std 8 admitted 1993 born 1980 from visnagar patel' -> filters + the words left for name search."""
    s = " " + text.lower() + " "
    filters, chips = {}, []

    def take(pattern, fn):
        nonlocal s
        m = re.search(pattern, s)
        if m:
            try:
                if fn(m):
                    s = s[:m.start()] + " " + s[m.end():]
            except ValueError:
                pass

    def std(m):
        v = norm_std(m.group(1))
        filters["std"] = v
        chips.append(f"Std {v}")
        return True

    def year(name, label):
        def f(m):
            filters[name] = m.group(1)
            chips.append(f"{label} {m.group(1)}")
            return True
        return f

    take(r"\b(?:std|standard|class)\.?\s*([0-9]{1,2}(?:st|nd|rd|th)?|[ivx]{1,4})\b", std)
    take(r"\b(?:born|birth|dob)\s*(?:in|on)?\s*((?:19|20)\d{2})\b", year("birth_year", "Born in"))
    take(r"\b(?:admitted|admission|joined|doa)\s*(?:in|on)?\s*((?:19|20)\d{2})\b", year("adm_year", "Admitted in"))
    take(r"\b(?:left|leaving|dol)\s*(?:in|on)?\s*((?:19|20)\d{2})\b", year("left_year", "Left in"))

    m = re.search(r"\bfrom\s+([a-z][a-z ]*)", s)
    if m:
        words = m.group(1).split()
        n = next((n for n in range(min(4, len(words)), 0, -1) if is_place(" ".join(words[:n]))), 1)
        p = " ".join(words[:n])
        if len(p) >= 3:
            filters["place"] = p
            chips.append(f"Born at {title(p)}")
            s = s[:m.start()] + " " + " ".join(words[n:]) + " " + s[m.end():]
    rest = " ".join(s.split())
    return filters, rest, chips
