"""Strict, rule-based Turkish/English question -> SQL patterns for the keyless demo mode.

Every word of the question must be accounted for: it either becomes part of the SQL
(column, value, number, aggregate, order, row count) or is a known filler word. If
anything is left over the request is rejected, because a wrong number that looks
right is worse than no answer.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date

GONE = "_"  # placeholder for a word that has been accounted for
NUM = r"-?\d+(?:\.\d+)?"

FILLERS = set("""
bir ve ile icin bana lutfen nedir ne kadar var mi mu olan olarak sahip alan ait icinde icindeki bulunan hangi hangisi hangileri kim kimler kimin kimlerin neresi nerede nereden nereye neyi olanlar olanlari olanlarin oldugu
tum tumu butun hepsi hepsini sadece yalnizca hesapla hesaplayip birlikte beraber bul ver soyle neler nelerdir de da veri verisi verileri verilerini
the a an of in on for from with is are was were me please what which who have has there that all only
calculate compute find give tell do does i we and data
""".split())
LIST_WORDS = {"goster", "listele", "getir", "sirala", "liste", "show", "list", "display"}
RECORD_WORDS = {"kayit", "kayd", "satir", "record", "row", "entry"}
# "kaçtır", "hangisiydi", "ne kadardı": the ending adds nothing to the question word.
QUESTION_ENDING = re.compile(r"(kac|kadar|kim|kimler|ne|neler|hangisi|hangileri|neresi|nerede)(?:y?di|ti|dir|tir|ydi)")
MEASURE_WORDS = {"sayi", "miktar", "tutar", "deger", "adet", "number", "amount", "value"}
SOLD_WORDS = {"satan", "satilan", "satildi", "satilmis", "satmis", "satti"}  # only next to a column that counts sold items
ENGLISH_HINTS = {"the", "in", "from", "with", "is", "are", "show", "list", "which", "who", "that", "how", "do", "does", "of",
                 "by", "count", "have", "has", "students", "and", "or", "all", "average", "total"}
COUNTABLE_PARTS = {"wins", "galibiyet", "tickets", "copies", "attendees", "units", "quantity", "bilet", "kopya", "katilimci", "adet", "miktar"}
# Verbs that add nothing, but only when the table has the column they talk about.
CONTEXT_VERBS = {
    "bulunuyor": {"city", "sehir", "il"}, "yasayan": {"city", "sehir", "il"}, "yasiyor": {"city", "sehir", "il"}, "oturan": {"city", "sehir", "il"}, "oturuyor": {"city", "sehir", "il"},
    "okuyan": {"department", "bolum", "grade", "sinif"}, "okuyor": {"department", "bolum", "grade", "sinif"},
    "satilan": {"price", "fiyat"}, "satilmis": {"price", "fiyat"},
    "toplayan": {"points", "puan"}, "toplamis": {"points", "puan"}, "topladi": {"points", "puan"},
    "katilan": {"attendees", "katilimci"}, "katildi": {"attendees", "katilimci"}, "katilmis": {"attendees", "katilimci"},
    "almis": {"gpa", "rainfall"}, "geliyor": {"city", "sehir", "il"}, "gelen": {"city", "sehir", "il"},
    "getirmis": {"revenue", "income", "gelir", "ciro"}, "getirdi": {"revenue", "income", "gelir", "ciro"}, "ayrilan": {"budget", "butce"}, "ayrilmis": {"budget", "butce"},
    "mucadele": {"league", "lig"}, "ediyor": {"league", "lig"}, "eden": {"league", "lig"}, "oynayan": {"league", "lig"}, "oynuyor": {"league", "lig"},
    "elde": {"revenue", "income", "gelir", "ciro"}, "ettik": {"revenue", "income", "gelir", "ciro"}, "etmis": {"revenue", "income", "gelir", "ciro"},
    "etti": {"revenue", "income", "gelir", "ciro"}, "edilen": {"revenue", "income", "gelir", "ciro"},
    "getiren": {"revenue", "income", "gelir", "ciro"}, "saglayan": {"revenue", "income", "gelir", "ciro"},
}
EVENT_VERBS = {"yapilmis", "yapildi", "yapilan", "gerceklesen", "gerceklesti", "verilmis", "verildi", "verilen", "duzenlenen", "duzenlenmis"}  # sales, events, shipments
MONTHS = {name: number for number, names in enumerate((
    "ocak january", "subat february", "mart march", "nisan april", "mayis may", "haziran june", "temmuz july",
    "agustos august", "eylul september", "ekim october", "kasim november", "aralik december"), 1) for name in names.split()}
YEAR_CONTEXT = {"uretilen", "uretilmis", "uretim", "yapilan", "cikan", "produced", "made", "manufactured", "built"}

COLUMN_SYNONYMS = {
    "revenue": {"gelir", "ciro", "tutar", "income", "gise", "hasilat", "box", "office"},
    "income": {"gelir", "ciro", "tutar", "revenue"},
    "amount": {"tutar", "miktar"},
    "expenses": {"gider", "harcama", "masraf", "expense"},
    "budget": {"butce"},
    "profit": {"kar", "kazanc"},
    "price": {"fiyat", "ucret", "priced"},
    "units": {"adet", "miktar", "birim", "quantity", "qty"},
    "quantity": {"adet", "miktar", "units", "qty"},
    "region": {"bolge", "yore"},
    "city": {"sehir", "sehr", "il"},
    "category": {"kategori", "tur", "tip"},
    "type": {"tur", "tip"},
    "genre": {"tur", "kategori"},
    "product": {"urun"},
    "customer": {"musteri", "client"},
    "date": {"tarih"},
    "month": {"ay"},
    "year": {"yil"},
    "days": {"gun", "sure"},
    "department": {"bolum", "departman"},
    "grade": {"sinif"},
    "gpa": {"not", "ortalama", "average"},
    "name": {"ad", "isim", "ism"},
    "brand": {"marka"},
    "model": {"model"},
    "fuel": {"yakit"},
    "temperature": {"sicaklik", "derece"},
    "rainfall": {"yagis", "yagmur"},
    "tickets": {"bilet"},
    "sold": {"satis"},
    "points": {"puan", "skor"},
    "wins": {"galibiyet"},
    "league": {"lig"},
    "team": {"takim"},
    "film": {"movie"},
    "book": {"kitap"},
    "event": {"etkinlik"},
    "copies": {"kopya", "copy"},
    "rating": {"puan", "degerlendirme"},
    "attendees": {"katilimci", "katilim", "kisi", "participant"},
    "delivery": {"teslimat", "teslim"},
    "distance": {"mesafe", "tasinan"},
    "km": {"kilometre"},
    "carrier": {"tasiyici", "kargo", "firma", "sirket"},
    "shipment": {"gonderi"},
    "status": {"durum"},
    "value": {"deger"},
}
# Words naming "one row" of a table. A question word from a group matches when the
# table label or one of its column names belongs to the same group.
ENTITY_GROUPS = [
    {"ogrenci", "student", "pupil"},
    {"arac", "araba", "otomobil", "car", "vehicle"},
    {"satis", "siparis", "sale", "order"},
    {"film", "movie"},
    {"kitap", "book"},
    {"takim", "team"},
    {"etkinlik", "event"},
    {"gonderi", "sevkiyat", "shipment"},
    {"gozlem", "observation"},
]
VALUE_SYNONYMS = {
    "delayed": ["geciken", "gecikmis", "gecikti"],
    "delivered": ["teslim edilen", "teslim edilmis", "teslim edildi"],
    "in transit": ["yolda", "yoldaki", "yolda olan"],
    "electric": ["elektrikli", "elektrik"],
    "hybrid": ["hibrit"],
    "gasoline": ["benzinli", "benzin"],
    "diesel": ["dizel"],
    "drama": ["dram"],
    "thriller": ["gerilim"],
    "sci fi": ["bilim kurgu", "science fiction"],
    "science fiction": ["bilim kurgu", "sci fi"],
    "fiction": ["kurgu"],
    "history": ["tarih"],
    "mystery": ["polisiye", "gizem"],
    "west": ["bati"], "east": ["dogu"], "north": ["kuzey"], "south": ["guney"], "aegean": ["ege"], "coast": ["sahil", "kiyi"], "central": ["merkez"],
    "subscriptions": ["abonelik"], "services": ["hizmet"], "consulting": ["danismanlik"], "first": ["birinci"],
    "conference": ["konferans"],
    "workshop": ["atolye"],
}
for _month, _number in MONTHS.items():
    VALUE_SYNONYMS.setdefault(_month, []).extend(m for m, n in MONTHS.items() if n == _number and m != _month)
# Verb forms that say the row does NOT have the value.
NEGATED_SYNONYMS = {
    "delivered": ["teslim edilmeyen", "teslim edilmemis", "teslim edilmedi", "not delivered", "undelivered"],
    "delayed": ["gecikmeyen", "gecikmemis", "gecikmedi", "not delayed"],
}
# Adjectives that name both a column and a direction: "en pahalı 3 araç".
SUPERLATIVE_COLUMNS = {
    "pahali": ("price", "DESC"), "ucuz": ("price", "ASC"), "yeni": ("year", "DESC"), "eski": ("year", "ASC"),
    "karli": ("kar", "DESC"), "sicak": ("temperature", "DESC"), "soguk": ("temperature", "ASC"), "yagisli": ("rainfall", "DESC"),
    "kalabalik": ("attendees", "DESC"), "hizli": ("days", "ASC"), "yavas": ("days", "DESC"),
    "most expensive": ("price", "DESC"), "cheapest": ("price", "ASC"), "newest": ("year", "DESC"), "oldest": ("year", "ASC"),
}
SUFFIXES = ("lar", "ler", "i", "u", "si", "su", "yi", "yu", "e", "a", "ye", "ya", "ne", "na", "ni", "nu",
            "de", "da", "te", "ta", "nde", "nda", "den", "dan", "ten", "tan", "nden", "ndan",
            "in", "un", "nin", "nun", "ki", "li", "lu", "la", "le", "yla", "yle", "s", "es")
SOFTENED = {"g": "k", "b": "p", "d": "t"}


def quote_ident(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def normalize(text: str) -> str:
    text = text.replace("İ", "i").lower().replace("ı", "i")
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def stems(word: str) -> set[str]:
    """The word plus every form reachable by removing common Turkish/English endings."""
    found, queue = {word}, [word]
    while queue:
        current = queue.pop()
        for suffix in SUFFIXES:
            if current.endswith(suffix) and len(current) - len(suffix) >= 2:
                stem = current[:-len(suffix)]
                for form in {stem, stem[:-1] + SOFTENED.get(stem[-1], stem[-1])}:
                    if form not in found:
                        found.add(form)
                        queue.append(form)
    return found


def clean_number(text: str) -> str:
    if re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+(?:,\d+)?", text):
        return text.replace(".", "").replace(",", ".")
    if re.fullmatch(r"-?\d{1,3}(?:,\d{3})+(?:\.\d+)?", text):
        return text.replace(",", "")
    return text.replace(",", ".")


def tokenize(text: str) -> list[tuple[str, str]]:
    """Return (normalized word, original word) pairs."""
    text = re.sub(r"(?<=\w)['’`´]\w+", "", unicodedata.normalize("NFC", text))
    pattern = r"\d{4}-\d{2}-\d{2}|(?:(?<![\w-])-)?\d+(?:[.,]\d+)*[^\W\d_]*|[^\W_]+|>=|<=|[<>=]"
    out: list[tuple[str, str]] = []
    for original in re.findall(pattern, text):
        word = normalize(original)
        if question_word := QUESTION_ENDING.fullmatch(word):
            word = question_word.group(1)
        elif spoken := re.fullmatch(r"(\w+m[iu]s|gun|lira|fazla|yuksek|dusuk|az|cok)[dt][iu]r", word):
            word = spoken.group(1)  # "satmıştır", "kaç gündür"
        match = re.fullmatch(r"(-?\d+(?:[.,]\d+)*)([a-z]*)", word)
        if match and (not match.group(2) or match.group(2) in SUFFIXES):
            word = clean_number(match.group(1))
        if word in {"km", "tl", "lira"} and out and re.fullmatch(NUM, out[-1][0]):
            continue  # unit written after a number
        scales = stems(word) & {"bin", "thousand", "milyon", "million"}
        if scales and out and re.fullmatch(NUM, out[-1][0]):
            scale = 1000 if scales & {"bin", "thousand"} else 1_000_000
            number, previous = out.pop()
            out.append((f"{float(number) * scale:.15g}", f"{previous} {original}"))
            continue
        out.append((word, original))
    return out


def words_of(text: str) -> list[str]:
    return [word for word, _ in tokenize(text.replace("_", " "))]


class Column:
    def __init__(self, raw: dict):
        self.name = raw["name"]
        self.numeric = (raw["type"] or "").upper() in ("INTEGER", "REAL", "NUMERIC")
        self.parts = [p for p in normalize(self.name).split("_") if p]
        self.is_id = self.parts[-1:] == ["id"]
        self.part_words = []
        for part in ([] if self.is_id else self.parts):
            vocabulary = {part} | COLUMN_SYNONYMS.get(part, set())
            for key, synonyms in COLUMN_SYNONYMS.items():
                if part in synonyms and part not in {"ortalama", "average"}:
                    vocabulary |= {key} | (synonyms - {"ortalama", "average"})
            self.part_words.append(vocabulary)
        self.vocabulary = set().union(*self.part_words) if self.part_words else set()
        self.sql = quote_ident(self.name)
        self.derived = None  # (Turkish, English) formula text for computed columns

    def matches(self, word: str) -> bool:
        return word != GONE and bool(stems(word) & self.vocabulary)

    def coverage(self, words: list[str]) -> float:
        """Share of the column name's own parts mentioned by these words."""
        hit = sum(any(stems(w) & vocab for w in words) for vocab in self.part_words)
        return hit / max(1, len(self.part_words))


def computed_column(name: str, sql: str, words: set[str], formula: str) -> Column:
    column = Column({"name": name, "type": "REAL"})
    column.parts, column.part_words, column.vocabulary, column.is_id = [], [words], words, False
    column.sql, column.derived = sql, formula
    return column


def reject(message: str):
    raise ValueError("Bu istek demo modunda güvenle çözümlenemedi: " + message +
                     " Soruyu sadeleştir ya da Gemini'yi bağla.")


class Question:
    """The question as a word list; words are blanked out once they are accounted for."""

    def __init__(self, text: str):
        pairs = tokenize(text)
        self.words = [w for w, _ in pairs]
        self.originals = [o for _, o in pairs]

    def take(self, *indexes: int):
        for index in indexes:
            self.words[index] = GONE

    def merge(self, start: int, end: int, word: str):
        """Replace a run of words by one word."""
        self.originals[start:end] = [" ".join(self.originals[start:end])]
        self.words[start:end] = [word]

    def find(self, pattern: str):
        """Find a whole-word regex; return (match, first word index, end index)."""
        text = " ".join(self.words)
        match = re.search(r"(?<!\S)(?:" + pattern + r")(?!\S)", text)
        if not match:
            return None
        start = text.count(" ", 0, match.start())
        return match, start, start + match.group(0).count(" ") + 1

    def pop(self, pattern: str):
        found = self.find(pattern)
        if found:
            self.take(*range(found[1], found[2]))
        return found

    def take_stem(self, vocabulary: set[str]) -> bool:
        hits = [i for i, w in enumerate(self.words) if w != GONE and stems(w) & vocabulary]
        self.take(*hits)
        return bool(hits)

    def column_at(self, index: int, step: int, columns: list[Column]):
        """Read a column phrase starting at index and walking in direction step."""
        used, measure, candidates = [], [], list(columns)
        while 0 <= index < len(self.words):
            word = self.words[index]
            narrowed = [c for c in candidates if c.matches(word)]
            if narrowed:
                candidates = narrowed
                used.append(index)
            elif word != GONE and step > 0 and used and stems(word) & {"tur", "tip"}:
                measure.append(index)  # "her yakıt türündeki"
            elif word != GONE and not used and not measure and stems(word) & (MEASURE_WORDS | ({"tur", "tip"} if step < 0 else set())):
                measure.append(index)  # "bilet sayısına göre"
            elif word != GONE and step > 0 and not used and word in {"the", "each", "their"}:
                measure.append(index)
            elif word != GONE and step < 0 and used and index > 0 and stems(word) & MEASURE_WORDS and any(c.matches(self.words[index - 1]) for c in candidates):
                measure.append(index)  # "yağış miktarı 22 mm"
            else:
                break
            index += step
        if not used:
            return None
        column = self.choose(candidates, [self.words[i] for i in used])
        if step > 0 and index < len(self.words) and (stems(self.words[index]) & {"sayi"} or
                                                     (self.words[index] in SOLD_WORDS and set(column.parts) & COUNTABLE_PARTS)):
            measure.append(index)
        self.take(*used, *measure)
        return column

    @staticmethod
    def choose(candidates: list[Column], words: list[str]) -> Column:
        ranked = sorted(candidates, key=lambda c: c.coverage(words), reverse=True)
        if len(ranked) > 1 and ranked[0].coverage(words) == ranked[1].coverage(words):
            reject(f"\"{ranked[0].name}\" ve \"{ranked[1].name}\" sütunlarından hangisinin kastedildiği belirsiz.")
        return ranked[0]


def entity_words(item: dict, columns: list[Column]) -> set[str]:
    label = {s for w in words_of(item["label"]) for s in stems(w)}
    names = label | {part for c in columns for part in c.parts}
    description = {s for w in words_of(item["description"] or "") for s in stems(w)}
    result = {w for w in words_of(item["label"]) if not re.fullmatch(NUM, w)} | (label - {"ornek"})
    for group in ENTITY_GROUPS:
        if group & (names | description):
            result |= group
    return result | {"ornek", "sample"}


def pick_table(question: str, schemas: list[dict]) -> dict:
    if not schemas:
        raise ValueError("Henüz içe aktarılmış veri yok. Önce bir CSV dosyası ekle.")
    if len(schemas) == 1:
        return schemas[0]
    asked = [w for w in words_of(question) if w not in FILLERS]
    scored = []
    for item in schemas:
        columns = [Column(c) for c in item["columns"]]
        entities = entity_words(item, columns) - {"ornek", "sample"}
        label = words_of(item["label"])
        exact = 10 if label and f" {' '.join(label)} " in f" {' '.join(words_of(question))} " else 0
        score = exact + sum(3 * bool(stems(w) & entities) + any(c.matches(w) for c in columns) for w in asked)
        scored.append((score, item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    if scored[0][0] == 0 or scored[0][0] == scored[1][0]:
        raise ValueError("Bu çalışma alanında birden fazla veri kaynağı var. Soruna tablo, dosya veya konu adını ekle.")
    return scored[0][1]


class ValueFilter:
    def __init__(self, column: Column, negated: bool):
        self.column, self.negated, self.values, self.at = column, negated, [], set()


NEGATION_AFTER = r"olmayan\w*|disinda\w*|haric|degil"
NEGATION_BEFORE = r"not|excluding|except|other than"
JOINERS = {"ve", "veya", "and", "or", "ile"}


def read_value_filters(q: Question, columns: list[Column], table: str, distinct_values) -> list[ValueFilter]:
    phrases: dict[tuple[str, ...], list[tuple[Column, str, bool]]] = {}
    for column in columns:
        if column.numeric:
            continue
        for value in distinct_values(table, column.name):
            own = tuple(words_of(value))
            known = [(own, False)] + [(tuple(p.split()), False) for p in VALUE_SYNONYMS.get(" ".join(own), [])]
            for words, negated in known + [(tuple(p.split()), True) for p in NEGATED_SYNONYMS.get(" ".join(own), [])]:
                if not words or (len(words) == 1 and (len(words[0]) < 2 or re.fullmatch(NUM, words[0]) or words[0] in FILLERS)):
                    continue
                phrases.setdefault(words, []).append((column, value, negated))
    filters: list[ValueFilter] = []
    for words in sorted(phrases, key=len, reverse=True):
        size, start = len(words), 0
        while start + size <= len(q.words):
            window = q.words[start:start + size]
            if tuple(window[:-1]) != words[:-1] or window[-1] == GONE or words[-1] not in stems(window[-1]):
                start += 1
                continue
            neighbours = [i for i in (start + size, start - 1) if 0 <= i < len(q.words)]
            options = phrases[words]
            named = [o for o in options if any(o[0].matches(q.words[i]) for i in neighbours)]
            options = named or options
            if len({(o[0].name, o[2]) for o in options}) > 1:
                reject(f"\"{' '.join(q.originals[start:start + size])}\" birden fazla sütunda geçiyor.")
            column, negated = options[0][0], options[0][2]
            q.take(*range(start, start + size))
            for i in neighbours:
                if column.matches(q.words[i]):
                    q.take(i)
                    if i + 1 < len(q.words) and q.words[i + 1] != GONE and stems(q.words[i + 1]) & {"tur", "tip"}:
                        q.take(i + 1)  # "dizel yakıt tipi"
                    break
            entry = next((f for f in filters if f.column is column and f.negated == negated), None)
            if not entry:
                entry = ValueFilter(column, negated)
                filters.append(entry)
            entry.values.extend(o[1] for o in options if o[1] not in entry.values)
            entry.at.update(range(start, start + size))
            start += size
    while found := q.find(NEGATION_AFTER):
        negate(q, filters, found[1], -1)
        q.take(found[1])
    while found := q.find(NEGATION_BEFORE):
        if not negate(q, filters, found[2] - 1, 1, optional=found[0].group(0) == "not"):
            break  # Turkish "not" (grade)
        q.take(*range(found[1], found[2]))
    if len({f.column.name for f in filters}) < len(filters):
        reject("aynı sütun için hem istenen hem istenmeyen değer verilmiş.")
    if q.find("veya|or"):
        if len(filters) != 1 or len(filters[0].values) < 2:
            reject("\"veya\" koşulu yalnızca aynı sütunun değerleri için destekleniyor.")
        q.pop("veya|or")
    return filters


def negate(q: Question, filters: list[ValueFilter], marker: int, step: int, optional=False) -> bool:
    """Negate the value list that touches the marker; refuse when its extent is unclear."""
    target, joined, index = None, False, marker + step
    reached: set[int] = set()
    while 0 <= index < len(q.words) and (q.words[index] in JOINERS | {GONE, "olan", "in", "from", "the"}):
        if q.words[index] in JOINERS:
            joined = True
        owner = next((f for f in filters if index in f.at), None)
        if owner and target and owner is not target:
            if joined:
                reject("olumsuz koşulun hangi değerleri kapsadığı belirsiz.")
            break
        if owner:
            target, joined = owner, False
            reached.add(index)
        index += step
    if not target:
        if optional:
            return False
        reject(f"\"{q.originals[marker]}\" olumsuz koşulunun hangi değere ait olduğu anlaşılamadı.")
    if target.at - reached or target.negated:
        reject("olumsuz koşulun hangi değerleri kapsadığı belirsiz.")
    target.negated = True
    return True


ISO = r"(\d{4}-\d{2}-\d{2})"
DATE_COMPARISONS = [
    (rf"{ISO}(?: ile| ve| and)? {ISO} aras\w+|between {ISO} and {ISO}", "BETWEEN"),
    (rf"{ISO} (?:ve sonra\w*|itibaren)|since {ISO}", ">="),
    (rf"{ISO} ve once\w*|until {ISO}", "<="),
    (rf"{ISO}(?: tarih\w*)? sonra\w*|after {ISO}", ">"),
    (rf"{ISO}(?: tarih\w*)? once\w*|before {ISO}", "<"),
    (rf"(?:on )?{ISO}(?: tarih\w*)?", "="),
]


def read_date_filters(q: Question, columns: list[Column], table: str, distinct_values) -> list[tuple[str, str]]:
    """Return (SQL condition, readable text) pairs for one ISO-formatted date column."""
    dates = [c for c in columns if not c.numeric and set(c.parts) & {"date", "tarih"}]
    if len(dates) != 1:
        return []
    column, names = dates[0], "|".join(MONTHS)
    values = distinct_values(table, column.name)
    if not values or not all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) for v in values):
        return []
    while found := q.find(rf"(\d{{1,2}}) ({names}) (\d{{4}})"):
        day, month, year = found[0].groups()
        try:
            q.merge(found[1], found[2], date(int(year), MONTHS[month], int(day)).isoformat())
        except ValueError:
            reject(f"\"{' '.join(q.originals[found[1]:found[2]])}\" geçerli bir tarih değil.")
    filters = []
    for pattern, operator in DATE_COMPARISONS:
        while found := q.pop(pattern):
            days = [g for g in found[0].groups() if g]
            filters.append((f"{column.sql} {operator} " + " AND ".join(f"'{d}'" for d in days), f"{column.name} {days[0]} – {days[1]} arasında" if len(days) == 2 else f"{column.name} {operator} {days[0]}"))
    if found := q.pop(rf"(?:(\d{{4}}) )?({names})(?:ta|te|da|de)?(?: (\d{{4}}))?(?: ay(?:i|in|inda|indaki|inin))?"):
        before, month, after = found[0].groups()
        year = before or after
        if year:
            filters.append((f"substr({column.sql}, 1, 7) = '{year}-{MONTHS[month]:02}'", f"{column.name} ayı = {year}-{MONTHS[month]:02}"))
        else:
            filters.append((f"substr({column.sql}, 6, 2) = '{MONTHS[month]:02}'", f"{column.name} ayı = {MONTHS[month]:02} (tüm yıllar)"))
    return filters


FROM = r"(?: (?:den|dan|ten|tan))?"
COMPARISONS = [
    (rf"({NUM})(?: ile| ve| and)? ({NUM}) aras\w+", "BETWEEN"),
    (rf"between ({NUM}) and ({NUM})", "BETWEEN"),
    (rf"(?:en az|at least|>=) ({NUM})", ">="),
    (rf"(?:en fazla|en cok|at most|<=) ({NUM})", "<="),
    (rf"({NUM}) (?:ve|veya)(?: daha)? (?:uzeri\w*|ustu\w*|yuksek|fazla|buyuk|cok)", ">="),
    (rf"({NUM}) (?:ve|veya)(?: daha)? (?:alti\w*|dusuk|az|kucuk)", "<="),
    (rf"({NUM}){FROM} (?:uzeri\w*|ustu\w*|fazla|buyuk|yuksek|cok|pahali|gecen\w*|asan\w*)", ">"),
    (rf"({NUM}){FROM} (?:alti\w*|az|kucuk|dusuk|ucuz)", "<"),
    (rf"(?:(?:greater|more|higher|bigger|larger) than|above|over|exceeding|>) ({NUM})", ">"),
    (rf"(?:(?:less|lower|smaller|fewer) than|below|under|<) ({NUM})", "<"),
    (rf"({NUM}) olan|= ({NUM})", "="),
]
YEAR_COMPARISONS = [
    (rf"({NUM}) (?:ve sonra\w*|itibaren)|since ({NUM})", ">="),
    (rf"({NUM}) ve once\w*", "<="),
    (r"((?:19|20)\d\d)(?: ile| ve)? ((?:19|20)\d\d)(?: yillari)? aras\w+(?= (?:uretil|yapil|cikan|model))", "BETWEEN"),
    (rf"({NUM})(?: yil\w*)?{FROM} sonra\w*|after ({NUM})", ">"),
    (rf"({NUM})(?: yil\w*)?{FROM} once\w*|before ({NUM})", "<"),
    (rf"({NUM}) (?:yilinda\w*|model\w*)|in (\d{{4}})", "="),
]


COMPARATIVE = r"fazla|buyuk|yuksek|cok|az|kucuk|dusuk|uzeri\w*|ustu\w*|alti\w*|gecen\w*|asan\w*"
AVERAGE_COMPARISONS = [
    (r"(?:genel )?ortalama(?:nin|dan)? (?:uzeri\w*|ustu\w*|fazla|buyuk|yuksek)|(?:above|over|(?:higher|greater|more) than)(?: the)? average", ">"),
    (r"(?:genel )?ortalama(?:nin|dan)? (?:alti\w*|az|kucuk|dusuk)|(?:below|under|(?:lower|less) than)(?: the)? average", "<"),
]


class NumberFilter:
    """column <operator> numbers; aggregate marks a condition on a whole group (HAVING)."""

    def __init__(self, column, operator: str, numbers: list[str], aggregate=None, to_average=False):
        self.column, self.operator, self.numbers = column, operator, numbers
        self.aggregate, self.to_average = aggregate, to_average


def read_number_filters(q: Question, numeric: list[Column], entities: set[str]) -> list[NumberFilter]:
    filters = []
    # "ortalama sıcaklığın üzerinde" -> "sıcaklığın ortalama üzerinde"
    if (found := q.find(rf"ortalama \w+ (?:uzeri\w*|ustu\w*|alti\w*)")) and any(c.matches(q.words[found[1] + 1]) for c in numeric):
        for items in (q.words, q.originals):
            items[found[1]], items[found[1] + 1] = items[found[1] + 1], items[found[1]]
    for pattern, operator in AVERAGE_COMPARISONS:
        while found := q.pop(pattern):
            column = q.column_at(found[1] - 1, -1, numeric) or q.column_at(found[2], 1, numeric)
            if not column:
                reject("ortalamayla karşılaştırılacak sayısal sütun anlaşılamadı.")
            filters.append(NumberFilter(column, operator, [], to_average=True))
    year = next((c for c in numeric if set(c.parts) & {"year", "yil"}), None)
    if year:
        for pattern, operator in YEAR_COMPARISONS:
            while found := q.pop(pattern):
                filters.append(NumberFilter(year, operator, [g for g in found[0].groups() if g]))
                q.take_stem(YEAR_CONTEXT)
    grade = next((c for c in numeric if set(c.parts) & {"grade", "sinif"}), None)
    if grade and (found := q.pop(rf"({NUM}) sinif\w*")):
        filters.append(NumberFilter(grade, "=", [found[0].group(1)]))
    if found := q.find(r"birden (?:fazla|cok)"):
        q.words[found[1]:found[2]] = ["1", "fazla"]
    elif found := q.find(r"more than one"):
        q.words[found[2] - 1] = "1"
    # "20 adetten fazla" -> "adetten 20 fazla", so the unit is read like any other column word.
    for i in range(len(q.words) - 2):
        if re.fullmatch(NUM, q.words[i]) and (re.fullmatch(COMPARATIVE, q.words[i + 2]) or q.words[i + 2] == "olan" and (i == 0 or q.words[i - 1] not in {"az", "fazla", "cok"})) and any(c.matches(q.words[i + 1]) for c in numeric):
            for items in (q.words, q.originals):
                items[i], items[i + 1] = items[i + 1], items[i]
    for pattern, operator in COMPARISONS:
        while found := q.find(pattern):
            match, start, end = found
            last = q.words[end - 1]
            q.take(*range(start, end))
            before = start - 1
            while before >= 0 and q.words[before] in {"is", "are", "of", "i"}:
                before -= 1
            column, aggregate = q.column_at(before, -1, numeric), None
            if column:
                while before >= 0 and q.words[before] == GONE:
                    before -= 1
                if before >= 0 and re.fullmatch(r"toplam\w*|total|ortalama\w*|average", q.words[before]):
                    aggregate = "SUM" if q.words[before].startswith("to") else "AVG"
                    q.take(before)
            elif last in {"pahali", "ucuz"}:
                column = next((c for c in numeric if c.matches("price")), None)
            elif operator != "=":
                after = end
                while after < len(q.words) and q.words[after] == "olan":
                    after += 1
                column = q.column_at(after, 1, numeric)
                if not column and after < len(q.words) and stems(q.words[after]) & entities:
                    q.take(after)
                    aggregate = "COUNT"  # "birden fazla öğrencisi olan bölümler"
            if not column and not aggregate:
                reject(f"\"{' '.join(q.originals[start:end])}\" koşulunun hangi sayısal sütuna ait olduğu anlaşılamadı.")
            if column and set(column.parts) & COUNTABLE_PARTS:
                q.pop("|".join(sorted(SOLD_WORDS)))
            filters.append(NumberFilter(column, operator, [g for g in match.groups() if g], aggregate))
    return filters


def read_direction(q: Question):
    """Return (direction, column part implied by the wording); "pahalıdan ucuza" implies the price."""
    high = r"(?:yuksek|buyuk|cok|fazla|pahali|yeni|uzun)(?:ten|tan|den|dan)"
    low = r"(?:dusuk|kucuk|az|ucuz|eski|kisa)(?:ten|tan|den|dan)"
    implied = "price" if q.find(rf"(?:en )?(?:pahali|ucuz)(?:tan|dan) (?:en )?(?:ucuza|pahaliya)") else "year" if q.find(r"(?:en )?(?:yeni|eski)den (?:en )?(?:eskiye|yeniye)") else None
    if q.pop(rf"(?:en )?{high}(?: (?:en )?(?:dusuge|kucuge|aza|ucuza|eskiye|kisaya))?(?: dogru)?|azalan\w*|descending|desc"):
        return "DESC", implied
    if q.pop(rf"(?:en )?{low}(?: (?:en )?(?:yuksege|buyuge|coga|fazlaya|pahaliya|yeniye|uzuna))?(?: dogru)?|artan\w*|ascending|asc"):
        return "ASC", implied
    return None, None


def read_superlative(q: Question, numeric: list[Column]):
    """Return (column or None, direction) for "en yüksek ..." style requests."""
    for word, (part, direction) in SUPERLATIVE_COLUMNS.items():
        if q.find(word if " " in word or word.endswith("est") else rf"en {word}\w*"):
            column = next((c for c in numeric if c.matches(part)), None)
            if not column:
                reject(f"\"{word}\" için uygun sütun yok.")
            q.pop(word if " " in word or word.endswith("est") else rf"en {word}\w*")
            return column, direction
    for pattern, direction in ((r"en (?:yuksek|buyuk|fazla|cok|uzun)|highest|largest|biggest|most|top|maksimum|maximum|max", "DESC"),
                               (r"en (?:dusuk|kucuk|az|kisa)|lowest|smallest|least|minimum|min", "ASC")):
        found = q.pop(pattern)
        if found:
            after = found[2]
            while after < len(q.words) and re.fullmatch(NUM, q.words[after]):
                after += 1
            return q.column_at(after, 1, numeric) or q.column_at(found[1] - 1, -1, numeric), direction
    return None


def add_computed_columns(q: Question, columns: list[Column]) -> list[Column]:
    """Profit (revenue - expenses) and "X başına Y" ratios, when the table has the needed columns."""
    numeric, extra = [c for c in columns if c.numeric and not c.is_id], []
    income = [c for c in numeric if set(c.parts) & {"revenue", "income", "gelir", "ciro"}]
    spent = [c for c in numeric if set(c.parts) & {"expenses", "expense", "cost", "gider", "harcama"}]
    if len(income) == len(spent) == 1 and not any(c.matches("kar") for c in columns):
        extra.append(computed_column("kar", f"({income[0].sql} - {spent[0].sql})", {"kar", "profit", "kazanc"}, f"{income[0].name} - {spent[0].name}"))
    found = q.find("basina|per")
    if found:
        at = found[1]
        turkish = q.words[at] == "basina"
        unit = q.column_at(at - 1, -1, numeric) if turkish else q.column_at(at + 1, 1, numeric)
        if unit:
            amount = q.column_at(at + 1, 1, numeric) if turkish else q.column_at(at - 1, -1, numeric)
            if not amount or amount is unit:
                reject(f"\"{q.originals[at]}\" oranı için bölünecek sayısal sütun anlaşılamadı.")
            start = end = at
            while start > 0 and q.words[start - 1] == GONE:
                start -= 1
            while end + 1 < len(q.words) and q.words[end + 1] == GONE:
                end += 1
            q.merge(start, end + 1, "zzoran")
            extra.append(computed_column(f"{amount.name}_per_{unit.name}", f"({amount.sql} * 1.0 / NULLIF({unit.sql}, 0))", {"zzoran"}, f"{amount.name} / {unit.name}"))
    return columns + extra


def build(question: str, schemas: list[dict], distinct_values, value_range, is_unique=lambda table, column: False) -> dict:
    item = pick_table(question, schemas)
    table, columns = item["table_name"], [Column(c) for c in item["columns"]]
    if not columns:
        raise ValueError("Seçilen veri kümesinde alan bulunamadı.")
    entities = entity_words(item, columns)
    q = Question(question)
    question_words = list(q.words)
    asked_average = any(re.fullmatch(r"ortalama\w*|average|avg|mean", w) for w in q.words)
    entity_column = next((c for c in columns if not c.numeric and not c.is_id and c.parts and set(c.parts) <= entities), None)

    named = False
    label = words_of(item["label"])
    for i in range(len(q.words) - len(label) + 1):
        if len(label) > 1 and q.words[i:i + len(label)] == label:
            q.take(*range(i, i + len(label)))
            named = True
    if found := q.find(r"kac (?:adet|tane) \w+"):  # "kaç adet sipariş" counts orders, not units
        if stems(q.words[found[2] - 1]) & entities:
            q.take(found[1] + 1)
    if found := q.find(r"kac tane"):
        q.take(found[1] + 1)
    if (found := q.find(r"kac (?:lira|tl)")) and any(set(c.parts) & {"price", "revenue", "budget", "expenses", "amount", "income"} for c in columns):
        q.take(found[1] + 1)
    if found := q.find(rf"{NUM} veya(?= (?:daha|uzeri\w*|ustu\w*|alti\w*|yuksek|fazla|buyuk|cok|dusuk|az|kucuk)(?!\S))"):
        q.words[found[2] - 1] = "ve"  # "4.6 veya daha yüksek" is one condition, not an alternative
    while found := q.find(r"hangi(?:si)?(?: \w+)? daha (?:fazla|cok|yuksek|buyuk|az|dusuk|kucuk)"):  # "hangisi daha fazla gelir" ranks the rows
        q.words[found[2] - 2] = "en"
    if any("sold" not in c.parts and c.matches("units") for c in columns) and not any(c.matches("urun") for c in columns):
        q.pop(r"urun\w*")  # "kaç adet ürün": the units column already counts products
    columns = add_computed_columns(q, columns)
    numeric = [c for c in columns if c.numeric and not c.is_id]
    unique = lambda c: not c.derived and is_unique(table, c.name)
    for word, part in (("aylik", "month"), ("yillik", "year")):  # "ortalama aylık gelir" is a row average only if each row is one month
        if any(c.matches(part) and unique(c) for c in columns):
            q.pop(word)

    # 1. "X'e göre" / "by X": grouping or sorting columns.
    by_columns: list[Column] = []
    marker = q.find(r"gore|bazinda|basina")
    step = -1
    if not marker:
        marker, step = q.find(r"by|per|for each|each|her"), 1
    if marker:
        q.take(*range(marker[1], marker[2]))
        index = marker[1] - 1 if step < 0 else marker[2]
        while len(by_columns) < 2 and (column := q.column_at(index, step, columns)):
            by_columns.append(column)
            while 0 <= index < len(q.words) and q.words[index] == GONE:
                index += step
            if not (0 <= index < len(q.words) and q.words[index] in {"ve", "and"}):
                break
            index += step
        by_columns = by_columns[::step]
        if not by_columns:
            reject("Gruplama veya sıralama için bir sütun eşleşmedi. Örneğin bölüm, şehir veya bölge adını belirt.")

    # 2. Order, row count and filters.
    direction, implied = read_direction(q)
    if implied and not by_columns:
        by_columns = [c for c in numeric if c.matches(implied)][:1]
    sort = bool(q.pop(r"sirala\w*|sirali|sort|sorted|order|ordered"))
    first = q.pop(rf"(?:ilk|first) (\d+)")
    limit = int(first[0].group(1)) if first else None
    date_filters = read_date_filters(q, columns, table, distinct_values)
    value_filters = read_value_filters(q, columns, table, distinct_values)
    if "not" in q.words and set(words_of(question)) & ENGLISH_HINTS:
        reject("olumsuz (not) koşulun hangi değere ait olduğu anlaşılamadı.")  # otherwise read as Turkish "not" (grade)
    number_filters = read_number_filters(q, numeric, entities)
    if asked_average and len(number_filters) == 1 and not number_filters[0].aggregate and not number_filters[0].to_average:
        others = [c for c in columns if not c.numeric and any(c.matches(w) for w in q.words if w not in FILLERS)]
        if others and not any(unique(c) for c in others) and not any(stems(w) & entities for w in q.words if w != GONE):
            number_filters[0].aggregate = "AVG"  # "ortalama notu 3'ten yüksek bölümler"
    having = [f for f in number_filters if f.aggregate]
    superlative = read_superlative(q, numeric)
    if superlative and limit is None:
        amount = q.pop(r"\d+")
        limit = int(amount[0].group(0)) if amount else None
    if limit is not None and limit < 1:
        reject("istenen kayıt sayısı en az 1 olmalı.")
    parts = {p for c in columns for p in c.parts}
    for verb, needed in CONTEXT_VERBS.items():
        if parts & needed:
            q.pop(verb)
    if entities & {"satis", "etkinlik", "gonderi"}:
        q.pop("|".join(sorted(EVENT_VERBS)))

    # 3. What to compute.
    listing = q.take_stem(LIST_WORDS)
    total = bool(q.pop(r"toplam\w*|total|sum"))
    average = bool(q.pop(r"ortalama\w*|average|avg|mean"))
    counted = q.pop(r"kac|how many|number of|count|sayisi\w*|sayilar\w*|adetleri\w*")
    count = bool(counted)
    if counted and counted[0].group(0) != "kac":
        q.pop("kac")  # "kitapların sayısı kaç?"
    different = bool(q.pop(r"farkli|distinct|unique|different"))
    if total and average and any(c.matches("gpa") for c in numeric) and "not" in question_words:
        average = False  # "not ortalamalarının toplamı": the column itself is a grade average
    if total and average:
        reject("toplam ve ortalama aynı anda istenmiş.")

    def leftover_columns(pool):
        hits = {}
        for c in pool:
            indexes = [i for i, w in enumerate(q.words) if w not in FILLERS and c.matches(w)]
            if indexes:
                hits[c.name] = (c, indexes)
        return hits

    def take_group():
        """The single text column named in the question that is not the row itself: "... olan bölümler"."""
        if by_columns:
            return by_columns[0] if len(by_columns) == 1 else None
        hits = [h for h in leftover_columns([c for c in columns if not c.numeric]).values()
                if not all(stems(q.words[i]) & entities for i in h[1])]
        if len(hits) != 1:
            return None
        q.take(*hits[0][1])
        return hits[0][0]

    if superlative and count:
        # "En düşük sıcaklık kaç derece?" asks for the value itself, not for a number of rows.
        after = counted[2]
        if not superlative[0] and counted[0].group(0).startswith("sayi") and counted[1] and stems(q.words[counted[1] - 1]) & entities:
            after = len(q.words)  # "sipariş sayısı en fazla olan kategori" ranks groups by their row count
        # "teslimat süresi kaç gündür": the unit repeats a column that was already named
        named_before = [c for c in numeric if any(c.matches(w) for w in q.words[:counted[1]])]
        while after < len(q.words) and q.words[after] != GONE and (superlative[0] and any(c.matches(q.words[after]) for c in [superlative[0]] + named_before) or q.words[after] in {"tl", "lira"}):
            q.take(after)
            after += 1
        if (not superlative[0] and after < len(q.words)) or any(w != GONE for w in q.words[after:]):
            reject("en yüksek/en düşük isteği ile sayma aynı soruda desteklenmiyor.")
        count = False
    if (count or total or average) and not (superlative or by_columns or having):
        asked = q.find(r"hangi \w+")  # "Hangi bölgede kaç satış yapılmış?" is a grouping
        if asked and any(c.matches(q.words[asked[1] + 1]) for c in columns if not c.numeric):
            by_columns = [q.column_at(asked[1] + 1, 1, [c for c in columns if not c.numeric])]

    metric = None
    if total or average or count:
        hits = leftover_columns([c for c in numeric if total or average or set(c.parts) & COUNTABLE_PARTS])
        if hits:
            most = max(len(i) for _, i in hits.values())
            best = [(c, i) for c, i in hits.values() if len(i) == most]
            metric = q.choose([c for c, _ in best], [q.words[i] for i in best[0][1]])
            q.take(*hits[metric.name][1])
            q.take_stem(MEASURE_WORDS)
            if set(metric.parts) & COUNTABLE_PARTS:
                q.pop("|".join(sorted(SOLD_WORDS)))
        elif superlative and superlative[0] and (total or average):
            metric = superlative[0]
        elif (total or average) and len(numeric) == 1 and q.take_stem({"deger", "value"}):
            metric = numeric[0]
    aggregate = None
    if metric:
        aggregate = "AVG" if average else "SUM"
        count = False  # "kaç" / "sayısı" only asked for the metric's amount
        if "zzoran" in metric.vocabulary:
            reject("oranların toplamı veya ortalaması desteklenmiyor.")
    elif average or (total and not count):
        reject("toplam veya ortalama için sayısal bir sütun eşleşmedi. Sütun adını soruya ekle.")

    # A ranking or a condition on whole groups: "en çok gelir getiren bölge", "toplam geliri 35000'i geçen bölgeler".
    group = None
    if having:
        if count or aggregate or superlative or sort or direction or limit is not None or not (group := take_group()):
            reject("toplam, ortalama veya sayı koşulunun hangi gruba uygulanacağı anlaşılamadı.")
    elif superlative and (aggregate or not superlative[0]):
        if not aggregate and q.take_stem(entities - {"ornek", "sample"}):
            aggregate = "COUNT"
        if aggregate:
            if superlative[0] and superlative[0] is not metric or sort or direction or not (group := take_group()):
                reject("en yüksek/en düşük toplamın hangi gruba ait olduğu anlaşılamadı.")
    elif superlative and asked_average and not by_columns and not any(stems(w) & entities for w in q.words if w != GONE):
        if group := take_group():  # "Not ortalaması en yüksek bölüm"
            aggregate, metric = "AVG", superlative[0]
    if group and group.numeric:
        reject("gruplama için metin türünde bir sütun gerekli.")

    distinct = None
    if count:
        hits = {n: h for n, h in leftover_columns(columns).items()
                if not all(stems(q.words[i]) & entities for i in h[1])}
        value_of = next(iter(hits.values())) if len(hits) == 1 else None
        if value_of and value_of[0].numeric and not different:
            # "Zeynep Kaya'nın notu kaç?", "Anka'nın kaç galibiyeti var?" ask for the value in a row, not for a number of rows.
            if not (value_filters or number_filters or date_filters):
                reject(f"\"{value_of[0].name}\" değeri hangi kayıt için isteniyor? Toplam mı, ortalama mı istediğini belirt.")
            if min(value_of[1]) > counted[1] and not any(unique(f.column) and len(f.values) == 1 and not f.negated for f in value_filters):
                reject(f"birden çok kaydın \"{value_of[0].name}\" değeri olabilir; toplam mı, ortalama mı istediğini belirt.")
            count = False
        elif len(hits) == 1:
            distinct, indexes = next(iter(hits.values()))
            low, high = min(indexes[0], counted[1]), max(indexes[-1], counted[2] - 1)
            if any(q.words[i] != GONE and i not in indexes for i in range(low, high + 1)):
                reject(f"neyin sayılacağı belirsiz: \"{q.originals[indexes[0]]}\" mı, kayıtlar mı?")
            q.take(*indexes)
            different = False
    projection: list[Column] = []
    if not (count or aggregate or group):
        for i, word in enumerate(q.words):
            if word == GONE or word in FILLERS or stems(word) & (entities | RECORD_WORDS):
                continue
            hits = [c for c in columns if c.matches(word)]
            if not hits and entity_column and stems(word) & {"ad", "isim", "ism", "name"}:
                hits = [entity_column]
            if len(hits) == 1:
                q.take(i)
                if i + 1 < len(q.words) and q.words[i + 1] != GONE and hits[0].numeric and stems(q.words[i + 1]) & MEASURE_WORDS:
                    q.take(i + 1)  # "yağış miktarı"
                if hits[0] not in projection:
                    projection.append(hits[0])

    # 4. Everything that is still unexplained blocks the query.
    named = q.take_stem(RECORD_WORDS | entities) or named
    unexplained = [q.originals[i] for i, w in enumerate(q.words) if w != GONE and w not in FILLERS]
    if different:
        unexplained.append("farklı")
    if unexplained:
        reject("şu ifadelerin SQL karşılığı bulunamadı: " + ", ".join(f'"{w}"' for w in unexplained) + ".")
    repeated = [c for c in projection if not c.numeric and not unique(c)] if not named else []
    if repeated and (number_filters or superlative):
        reject(f"bir \"{repeated[0].name}\" değeri birden çok kayıtta geçiyor; tek kayıt mı, toplam mı, ortalama mı istediğini belirt.")
    if projection and entity_column and entity_column not in projection and (named or all(c.derived for c in projection)):
        projection.insert(0, entity_column)

    # 5. Assemble SQL and the plain-language explanation.
    source = quote_ident(table)
    shown = lambda c: c.sql + (f" AS {quote_ident(c.name)}" if c.derived else "")
    where, tr, en = [], [], []
    notes_tr, notes_en = [], []
    for f in value_filters:
        column, values = f.column, f.values
        literals = ["'" + v.replace("'", "''") + "'" for v in values]
        single = len(values) == 1
        operator = ("<>" if single else "NOT IN") if f.negated else ("=" if single else "IN")
        where.append(f"{column.sql} {operator} " + (literals[0] if single else f"({', '.join(literals)})"))
        sign = "≠" if f.negated else "="
        tr.append(f"{column.name} {sign} {(' ve ' if f.negated else ' veya ').join(values)}")
        en.append(f"{column.name} {sign} {(' and ' if f.negated else ' or ').join(values)}")
    for condition, text in date_filters:
        where.append(condition)
        tr.append(text)
        en.append(text.replace("ayı", "month").replace("tüm yıllar", "all years").replace(" arasında", " (range)"))
    group_conditions = []
    for f in number_filters:
        if f.to_average:
            where.append(f"{f.column.sql} {f.operator} (SELECT AVG({f.column.sql}) FROM {source})")
            tr.append(f"{f.column.name} {f.operator} tüm kayıtların ortalaması")
            en.append(f"{f.column.name} {f.operator} the average of all rows")
            continue
        numbers = f.numbers
        name_tr = name_en = f.column.name if f.column else ""
        if f.aggregate:
            expression = f"{f.aggregate}({f.column.sql if f.column else '*'})"
            group_conditions.append((expression, f"{expression} {f.operator} " + " AND ".join(numbers)))
            name_tr = {"SUM": f"{name_tr} toplamı", "AVG": f"{name_tr} ortalaması", "COUNT": "kayıt sayısı"}[f.aggregate]
            name_en = {"SUM": f"total {name_en}", "AVG": f"average {name_en}", "COUNT": "row count"}[f.aggregate]
        else:
            where.append(f"{f.column.sql} {f.operator} " + " AND ".join(numbers))
        tr.append(f"{name_tr} {numbers[0]}–{numbers[1]} arasında" if len(numbers) == 2 else f"{name_tr} {f.operator} {numbers[0]}")
        en.append(f"{name_en} between {numbers[0]} and {numbers[1]}" if len(numbers) == 2 else f"{name_en} {f.operator} {numbers[0]}")
        if f.aggregate or f.column.derived:
            continue
        low, high = value_range(table, f.column.name)
        if low is not None and all(float(n) < low or float(n) > high for n in numbers):
            notes_tr.append(f"Dikkat: {f.column.name} sütunundaki değerler {low}–{high} arasında; sorudaki {'–'.join(numbers)} bu ölçeğin dışında.")
            notes_en.append(f"Note: {f.column.name} values range from {low} to {high}; {'–'.join(numbers)} is outside that scale.")
    condition = (" WHERE " + " AND ".join(where)) if where else ""
    for c in columns:
        if c.derived and c.sql in " ".join([condition] + [shown(x) for x in projection + by_columns] + [x.sql for x in (metric, superlative and superlative[0]) if x] + [e for e, _ in group_conditions]):
            notes_tr.append(f"“{c.name}” sütunu tabloda yok; {c.derived} olarak hesaplandı.")
            notes_en.append(f"“{c.name}” is not in the table; it was computed as {c.derived}.")
    if superlative:
        order = superlative[1]
        word_tr, word_en = ("en yüksek", "highest") if order == "DESC" else ("en düşük", "lowest")
        function = "MAX" if order == "DESC" else "MIN"

    if having:
        extras = ", ".join(f"{e} AS {quote_ident(a)}" for a, e in dict(zip([f"{f.aggregate.lower()}_{f.column.name}" if f.column else "kayit_sayisi" for f in having], [e for e, _ in group_conditions])).items())
        sql = f"SELECT {group.sql}, {extras} FROM {source}{condition} GROUP BY {group.sql} HAVING " + " AND ".join(c for _, c in group_conditions) + f" ORDER BY {group.sql}"
        what_tr, what_en = f"Koşula uyan “{group.name}” grupları listelendi", f"Listed the “{group.name}” groups that meet the condition"
    elif group:
        expression = f"{aggregate}({metric.sql if metric else '*'})"
        alias = quote_ident(f"{aggregate.lower()}_{metric.name}" if metric else "kayit_sayisi")
        grouped = f"SELECT {group.sql}, {expression} AS {alias} FROM {source}{condition} GROUP BY {group.sql}"
        name_tr = {"SUM": "toplam {}", "AVG": "ortalama {}", "COUNT": "kayıt sayısı"}[aggregate].format(metric and metric.name)
        name_en = {"SUM": "total {}", "AVG": "average {}", "COUNT": "number of rows"}[aggregate].format(metric and metric.name)
        if limit is not None:
            sql = f"{grouped} ORDER BY {alias} {order} LIMIT {limit}"
        else:
            sql = f"{grouped} HAVING {expression} = (SELECT {function}(v) FROM (SELECT {expression} AS v FROM {source}{condition} GROUP BY {group.sql}))"
        what_tr, what_en = f"{name_tr} değeri {word_tr} {limit or ''} “{group.name}” bulundu".replace("  ", " "), f"Found the {limit or ''} “{group.name}” with the {word_en} {name_en}".replace("  ", " ")
    elif count or aggregate:
        if superlative or (limit is not None):
            reject("sıralama/adet isteği ile hesaplama aynı soruda desteklenmiyor.")
        if aggregate:
            alias, expression = f"{aggregate.lower()}_{metric.name}", f"{aggregate}({metric.sql})"
            what_tr = f"“{metric.name}” {'ortalaması' if aggregate == 'AVG' else 'toplamı'} hesaplandı"
            what_en = f"Computed the {'average' if aggregate == 'AVG' else 'total'} of “{metric.name}”"
        elif distinct:
            alias, expression = f"farkli_{distinct.name}", f"COUNT(DISTINCT {distinct.sql})"
            what_tr, what_en = f"Farklı “{distinct.name}” değerleri sayıldı", f"Counted distinct “{distinct.name}” values"
        else:
            alias, expression = "kayit_sayisi", "COUNT(*)"
            what_tr, what_en = "Kayıtlar sayıldı", "Counted rows"
        if by_columns:
            keys = ", ".join(c.sql for c in by_columns)
            names = "”, “".join(c.name for c in by_columns)
            sql = f"SELECT {keys}, {expression} AS {quote_ident(alias)} FROM {source}{condition} GROUP BY {keys} ORDER BY {quote_ident(alias)} {direction or 'DESC'}"
            what_tr += f"; “{names}” sütununa göre gruplandı"
            what_en += f"; grouped by “{names}”"
        elif sort or direction:
            reject("tek bir sonuç sıralanamaz; hangi sütuna göre gruplanacağını belirt.")
        else:
            sql = f"SELECT {expression} AS {quote_ident(alias)} FROM {source}{condition}"
    elif superlative:
        column = superlative[0]
        if len(by_columns) > 1:
            reject("iki sütuna göre gruplama ile en yüksek/en düşük isteği desteklenmiyor.")
        by_column = by_columns[0] if by_columns else None
        column = column or by_column
        if not column or not column.numeric or sort or direction:
            reject("en yüksek/en düşük için sayısal bir sütun eşleşmedi.")
        if by_column is column:
            by_column = None
        chosen = list(dict.fromkeys(([by_column] if by_column else []) + projection + [column]))
        selected = ", ".join(map(shown, chosen)) if projection or column.derived and not named else "*" + (f", {shown(column)}" if column.derived else "")
        if by_column:
            if by_column.numeric or limit is not None:
                reject("bu gruplama ile en yüksek/en düşük isteği desteklenmiyor.")
            key = by_column.sql
            if named or projection:
                sql = (f"SELECT {selected} FROM {source}{condition}{' AND' if where else ' WHERE'} ({key}, {column.sql}) IN "
                       f"(SELECT {key}, {function}({column.sql}) FROM {source}{condition} GROUP BY {key}) ORDER BY {key}")
            else:
                sql = f"SELECT {key}, {function}({column.sql}) AS {quote_ident(function.lower() + '_' + column.name)} FROM {source}{condition} GROUP BY {key} ORDER BY {key}"
            what_tr, what_en = f"Her “{by_column.name}” için “{column.name}” değeri {word_tr} olan bulundu", f"Found the {word_en} “{column.name}” for each “{by_column.name}”"
        elif limit is not None:
            sql = f"SELECT {selected} FROM {source}{condition} ORDER BY {column.sql} {order} LIMIT {limit}"
            what_tr, what_en = f"“{column.name}” değeri {word_tr} {limit} kayıt listelendi", f"Listed the {limit} rows with the {word_en} “{column.name}”"
        elif named or projection and any(c is not column for c in projection):
            sql = f"SELECT {selected} FROM {source}{condition}{' AND' if where else ' WHERE'} {column.sql} = (SELECT {function}({column.sql}) FROM {source}{condition})"
            what_tr, what_en = f"“{column.name}” değeri {word_tr} olan kayıtlar listelendi", f"Listed the rows with the {word_en} “{column.name}”"
        else:
            sql = f"SELECT {function}({column.sql}) AS {quote_ident(function.lower() + '_' + column.name)} FROM {source}{condition}"
            what_tr, what_en = f"{word_tr} “{column.name}” değeri bulundu", f"Found the {word_en} “{column.name}”"
    else:
        by_column = by_columns[0] if len(by_columns) == 1 else None
        if by_columns and not (sort or direction):
            if not (by_column and projection and unique(by_column)):  # one row per month: "her ayın kârı" needs no grouping
                reject("gruplanan kayıtlar için sayı, toplam veya ortalama iste ya da \"sırala\" de.")
            projection = list(dict.fromkeys([by_column] + projection))
            by_column = None
        elif len(by_columns) > 1:
            reject("aynı anda tek bir sütuna göre sıralanabilir.")
        if (sort or direction) and not by_column:
            reject("hangi sütuna göre sıralanacağı anlaşılamadı.")
        if not (listing or sort or where or limit is not None or projection):
            reject("neyi listelemek, saymak veya hesaplamak istediğin anlaşılamadı.")
        selected = ", ".join(map(shown, projection)) or "*"
        once = "DISTINCT " if repeated and len(projection) == 1 and not by_column and limit is None else ""
        sql = f"SELECT {once}{selected} FROM {source}{condition}"
        names = ", ".join(c.name for c in projection)
        what_tr = f"Kayıtların {names} bilgisi listelendi" if projection else "Kayıtlar listelendi"
        what_en = f"Listed {names} for the rows" if projection else "Listed rows"
        if once:
            what_tr, what_en = f"Farklı {names} değerleri listelendi", f"Listed the distinct {names} values"
        if by_column:
            order = direction or "ASC"
            sql += f" ORDER BY {by_column.sql} {order}"
            what_tr += f"; “{by_column.name}” sütununa göre {'azalan' if order == 'DESC' else 'artan'} sıralandı"
            what_en += f"; sorted by “{by_column.name}” {'descending' if order == 'DESC' else 'ascending'}"
        if limit is not None:
            sql += f" LIMIT {limit}"
            what_tr += f"; ilk {limit} kayıt alındı"
            what_en += f"; first {limit} rows only"
    what_tr = what_tr[0].replace("e", "E").replace("t", "T").replace("o", "O").replace("k", "K") + what_tr[1:]
    filter_tr = "Filtre: " + "; ".join(tr) + "." if tr else "Filtre uygulanmadı."
    filter_en = "Filter: " + "; ".join(en) + "." if en else "No filter applied."
    return {"sql": sql, "explanation": {"tr": " ".join([what_tr + ".", filter_tr, *notes_tr]),
                                        "en": " ".join([what_en + ".", filter_en, *notes_en])}}
