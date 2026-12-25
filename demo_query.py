"""Strict, rule-based Turkish/English question -> SQL patterns for the keyless demo mode.

Every word of the question must be accounted for: it either becomes part of the SQL
(column, value, number, aggregate, order, row count) or is a known filler word. If
anything is left over the request is rejected, because a wrong number that looks
right is worse than no answer.
"""
from __future__ import annotations

import re
import unicodedata

GONE = "_"  # placeholder for a word that has been accounted for
NUM = r"-?\d+(?:\.\d+)?"

FILLERS = set("""
bir ve ile icin bana lutfen nedir ne kadar var mi mu olan olarak sahip alan ait icinde icindeki bulunan hangi hangisi kim
tum tumu butun hepsi hepsini sadece yalnizca hesapla bul ver soyle neler nelerdir de da veri verisi verileri verilerini
the a an of in on for from with is are was were me please what which who have has there that all only
calculate compute find give tell do does i we and data
""".split())
LIST_WORDS = {"goster", "listele", "getir", "sirala", "liste", "show", "list", "display"}
RECORD_WORDS = {"kayit", "kayd", "satir", "record", "row", "entry"}
MEASURE_WORDS = {"sayi", "miktar", "tutar", "deger", "adet", "number", "amount", "value"}
SOLD_WORDS = {"satan", "satilan", "satildi"}  # only next to a column that counts sold items
ENGLISH_HINTS = {"the", "in", "from", "with", "is", "are", "show", "list", "which", "who", "that", "how", "do", "does", "of",
                 "by", "count", "have", "has", "students", "and", "or", "all", "average", "total"}
COUNTABLE_PARTS = {"tickets", "copies", "attendees", "units", "quantity", "bilet", "kopya", "katilimci", "adet", "miktar"}
YEAR_CONTEXT = {"uretilen", "uretilmis", "uretim", "yapilan", "cikan", "produced", "made", "manufactured", "built"}

COLUMN_SYNONYMS = {
    "revenue": {"gelir", "ciro", "tutar", "income", "gise", "hasilat", "box", "office"},
    "income": {"gelir", "ciro", "tutar", "revenue"},
    "amount": {"tutar", "miktar"},
    "expenses": {"gider", "harcama", "masraf", "expense"},
    "budget": {"butce"},
    "profit": {"kar", "kazanc"},
    "price": {"fiyat", "ucret", "priced"},
    "units": {"adet", "miktar", "quantity", "qty"},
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
    "points": {"puan", "skor"},
    "wins": {"galibiyet"},
    "league": {"lig"},
    "team": {"takim"},
    "film": {"movie"},
    "book": {"kitap"},
    "event": {"etkinlik"},
    "copies": {"kopya", "copy"},
    "rating": {"puan", "degerlendirme"},
    "attendees": {"katilimci", "participant"},
    "delivery": {"teslimat", "teslim"},
    "distance": {"mesafe", "tasinan"},
    "km": {"kilometre"},
    "carrier": {"tasiyici", "kargo"},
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
    {"gonderi", "shipment"},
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
    "mystery": ["polisiye"],
    "conference": ["konferans"],
    "workshop": ["atolye"],
}
# Adjectives that name both a column and a direction: "en pahalı 3 araç".
SUPERLATIVE_COLUMNS = {
    "pahali": ("price", "DESC"), "ucuz": ("price", "ASC"), "yeni": ("year", "DESC"), "eski": ("year", "ASC"),
    "most expensive": ("price", "DESC"), "cheapest": ("price", "ASC"), "newest": ("year", "DESC"), "oldest": ("year", "ASC"),
}
SUFFIXES = ("lar", "ler", "i", "u", "si", "su", "yi", "yu", "e", "a", "ye", "ya", "ne", "na", "ni", "nu",
            "de", "da", "te", "ta", "nde", "nda", "den", "dan", "ten", "tan", "nden", "ndan",
            "in", "un", "nin", "nun", "ki", "li", "lu", "s", "es")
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

    def matches(self, word: str) -> bool:
        return word != GONE and bool(stems(word) & self.vocabulary)

    def coverage(self, words: list[str]) -> float:
        """Share of the column name's own parts mentioned by these words."""
        hit = sum(any(stems(w) & vocab for w in words) for vocab in self.part_words)
        return hit / max(1, len(self.part_words))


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
            elif word != GONE and not used and not measure and stems(word) & (MEASURE_WORDS | ({"tur", "tip"} if step < 0 else set())):
                measure.append(index)  # "bilet sayısına göre"
            elif word != GONE and step > 0 and not used and word in {"the", "each", "their"}:
                measure.append(index)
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


def read_value_filters(q: Question, columns: list[Column], table: str, distinct_values) -> list[tuple[Column, list[str]]]:
    phrases: dict[tuple[str, ...], list[tuple[Column, str]]] = {}
    for column in columns:
        if column.numeric:
            continue
        for value in distinct_values(table, column.name):
            own = tuple(words_of(value))
            for words in [own] + [tuple(p.split()) for p in VALUE_SYNONYMS.get(" ".join(own), [])]:
                if not words or (len(words) == 1 and (len(words[0]) < 2 or re.fullmatch(NUM, words[0]) or words[0] in FILLERS)):
                    continue
                phrases.setdefault(words, []).append((column, value))
    filters: list[tuple[Column, list[str]]] = []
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
            if len({c.name for c, _ in options}) > 1:
                reject(f"\"{' '.join(q.originals[start:start + size])}\" birden fazla sütunda geçiyor.")
            column = options[0][0]
            q.take(*range(start, start + size))
            for i in neighbours:
                if column.matches(q.words[i]):
                    q.take(i)
                    break
            values = [v for _, v in options]
            existing = next((f for f in filters if f[0] is column), None)
            if existing:
                existing[1].extend(v for v in values if v not in existing[1])
            else:
                filters.append((column, list(dict.fromkeys(values))))
            start += size
    if q.find("veya|or"):
        if len(filters) != 1 or len(filters[0][1]) < 2:
            reject("\"veya\" koşulu yalnızca aynı sütunun değerleri için destekleniyor.")
        q.pop("veya|or")
    return filters


FROM = r"(?: (?:den|dan|ten|tan))?"
COMPARISONS = [
    (rf"({NUM}) (?:ile|ve|and) ({NUM}) aras\w+", "BETWEEN"),
    (rf"between ({NUM}) and ({NUM})", "BETWEEN"),
    (rf"(?:en az|at least|>=) ({NUM})", ">="),
    (rf"(?:en fazla|en cok|at most|<=) ({NUM})", "<="),
    (rf"({NUM}) (?:ve|veya) (?:uzeri\w*|ustu\w*)", ">="),
    (rf"({NUM}) (?:ve|veya) alti\w*", "<="),
    (rf"({NUM}){FROM} (?:uzeri\w*|ustu\w*|fazla|buyuk|yuksek|cok)", ">"),
    (rf"({NUM}){FROM} (?:alti\w*|az|kucuk|dusuk)", "<"),
    (rf"(?:(?:greater|more|higher|bigger|larger) than|above|over|exceeding|>) ({NUM})", ">"),
    (rf"(?:(?:less|lower|smaller|fewer) than|below|under|<) ({NUM})", "<"),
    (rf"({NUM}) olan|= ({NUM})", "="),
]
YEAR_COMPARISONS = [
    (rf"({NUM})(?: yil\w*)?{FROM} sonra\w*|after ({NUM})", ">"),
    (rf"({NUM})(?: yil\w*)?{FROM} once\w*|before ({NUM})", "<"),
    (rf"({NUM}) (?:yilinda\w*|model\w*)|in (\d{{4}})", "="),
]


def read_number_filters(q: Question, numeric: list[Column]) -> list[tuple[Column, str, list[str]]]:
    filters = []
    year = next((c for c in numeric if set(c.parts) & {"year", "yil"}), None)
    if year:
        for pattern, operator in YEAR_COMPARISONS:
            while found := q.pop(pattern):
                filters.append((year, operator, [g for g in found[0].groups() if g]))
        if filters:
            q.take_stem(YEAR_CONTEXT)
    for pattern, operator in COMPARISONS:
        while found := q.find(pattern):
            match, start, end = found
            q.take(*range(start, end))
            before = start - 1
            while before >= 0 and q.words[before] in {"is", "are", "of", "i"}:
                before -= 1
            column = q.column_at(before, -1, numeric)
            if not column and operator != "=":
                after = end
                while after < len(q.words) and q.words[after] == "olan":
                    after += 1
                column = q.column_at(after, 1, numeric)
            if not column:
                reject(f"\"{' '.join(q.originals[start:end])}\" koşulunun hangi sayısal sütuna ait olduğu anlaşılamadı.")
            filters.append((column, operator, [g for g in match.groups() if g]))
    return filters


def read_direction(q: Question):
    high = r"(?:yuksek|buyuk|cok|fazla|pahali|yeni)(?:ten|tan|den|dan)"
    low = r"(?:dusuk|kucuk|az|ucuz|eski)(?:ten|tan|den|dan)"
    if q.pop(rf"(?:en )?{high}(?: (?:en )?(?:dusuge|kucuge|aza|ucuza|eskiye))?(?: dogru)?|azalan\w*|descending|desc"):
        return "DESC"
    if q.pop(rf"(?:en )?{low}(?: (?:en )?(?:yuksege|buyuge|coga|fazlaya|pahaliya|yeniye))?(?: dogru)?|artan\w*|ascending|asc"):
        return "ASC"
    return None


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


def build(question: str, schemas: list[dict], distinct_values, value_range) -> dict:
    item = pick_table(question, schemas)
    table, columns = item["table_name"], [Column(c) for c in item["columns"]]
    if not columns:
        raise ValueError("Seçilen veri kümesinde alan bulunamadı.")
    numeric = [c for c in columns if c.numeric and not c.is_id]
    entities = entity_words(item, columns)
    q = Question(question)
    if "not" in q.words and set(q.words) & ENGLISH_HINTS:
        reject("olumsuz (not) koşullar desteklenmiyor.")  # otherwise read as Turkish "not" (grade)

    named = False
    label = words_of(item["label"])
    for i in range(len(q.words) - len(label) + 1):
        if len(label) > 1 and q.words[i:i + len(label)] == label:
            q.take(*range(i, i + len(label)))
            named = True

    # 1. "X'e göre" / "by X": grouping or sorting column.
    by_column = None
    marker = q.find(r"gore|bazinda|basina")
    if marker:
        q.take(marker[1])
        by_column = q.column_at(marker[1] - 1, -1, columns)
    else:
        marker = q.find(r"by|per|for each|each|her")
        if marker:
            q.take(*range(marker[1], marker[2]))
            by_column = q.column_at(marker[2], 1, columns)
    if marker and not by_column:
        reject("Gruplama veya sıralama için bir sütun eşleşmedi. Örneğin bölüm, şehir veya bölge adını belirt.")

    # 2. Order, row count and filters.
    direction = read_direction(q)
    sort = bool(q.pop(r"sirala\w*|sirali|sort|sorted|order|ordered"))
    first = q.pop(rf"(?:ilk|first) (\d+)")
    limit = int(first[0].group(1)) if first else None
    value_filters = read_value_filters(q, columns, table, distinct_values)
    number_filters = read_number_filters(q, numeric)
    superlative = read_superlative(q, numeric)
    if superlative and limit is None:
        amount = q.pop(r"\d+")
        limit = int(amount[0].group(0)) if amount else None
    if limit is not None and limit < 1:
        reject("istenen kayıt sayısı en az 1 olmalı.")

    # 3. What to compute.
    listing = q.take_stem(LIST_WORDS)
    total = bool(q.pop(r"toplam\w*|total|sum"))
    average = bool(q.pop(r"ortalama\w*|average|avg|mean"))
    count = bool(q.pop(r"kac|how many|number of|count|sayisi\w*|sayilar\w*|adetleri\w*"))
    different = bool(q.pop(r"farkli|distinct|unique|different"))
    if total and average:
        reject("toplam ve ortalama aynı anda istenmiş.")

    def leftover_columns(pool):
        hits = {}
        for c in pool:
            indexes = [i for i, w in enumerate(q.words) if w not in FILLERS and c.matches(w)]
            if indexes:
                hits[c.name] = (c, indexes)
        return hits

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
        elif (total or average) and len(numeric) == 1 and q.take_stem({"deger", "value"}):
            metric = numeric[0]
    aggregate = None
    if metric:
        aggregate = "AVG" if average else "SUM"
        count = False  # "kaç" / "sayısı" only asked for the metric's amount
    elif average or (total and not count):
        reject("toplam veya ortalama için sayısal bir sütun eşleşmedi. Sütun adını soruya ekle.")

    distinct = None
    if count:
        hits = {n: h for n, h in leftover_columns(columns).items()
                if not all(stems(q.words[i]) & entities for i in h[1])}
        if len(hits) == 1:
            distinct, indexes = next(iter(hits.values()))
            q.take(*indexes)
            different = False
    projection = []
    if listing and not (count or aggregate or superlative):
        for i, word in enumerate(q.words):
            if word in FILLERS or stems(word) & (entities | RECORD_WORDS):
                continue
            hits = [c for c in columns if c.matches(word)]
            if len(hits) == 1:
                q.take(i)
                if hits[0] not in projection:
                    projection.append(hits[0])

    # 4. Everything that is still unexplained blocks the query.
    named = q.take_stem(RECORD_WORDS | entities) or named
    unexplained = [q.originals[i] for i, w in enumerate(q.words) if w != GONE and w not in FILLERS]
    if different:
        unexplained.append("farklı")
    if unexplained:
        reject("şu ifadelerin SQL karşılığı bulunamadı: " + ", ".join(f'"{w}"' for w in unexplained) + ".")

    # 5. Assemble SQL and the plain-language explanation.
    where, tr, en = [], [], []
    for column, values in value_filters:
        literals = ["'" + v.replace("'", "''") + "'" for v in values]
        ident = quote_ident(column.name)
        where.append(f"{ident} = {literals[0]}" if len(values) == 1 else f"{ident} IN ({', '.join(literals)})")
        tr.append(f"{column.name} = {' veya '.join(values)}")
        en.append(f"{column.name} = {' or '.join(values)}")
    notes_tr, notes_en = [], []
    for column, operator, numbers in number_filters:
        where.append(f"{quote_ident(column.name)} {operator} " + " AND ".join(numbers))
        text = f"{column.name} {operator} "
        tr.append(f"{column.name} {numbers[0]}–{numbers[1]} arasında" if len(numbers) == 2 else text + numbers[0])
        en.append(f"{column.name} between {numbers[0]} and {numbers[1]}" if len(numbers) == 2 else text + numbers[0])
        low, high = value_range(table, column.name)
        if low is not None and all(float(n) < low or float(n) > high for n in numbers):
            notes_tr.append(f"Dikkat: {column.name} sütunundaki değerler {low}–{high} arasında; sorudaki {'–'.join(numbers)} bu ölçeğin dışında.")
            notes_en.append(f"Note: {column.name} values range from {low} to {high}; {'–'.join(numbers)} is outside that scale.")
    source, condition = quote_ident(table), (" WHERE " + " AND ".join(where)) if where else ""

    if count or aggregate:
        if superlative or (limit is not None):
            reject("sıralama/adet isteği ile hesaplama aynı soruda desteklenmiyor.")
        if aggregate:
            alias, expression = f"{aggregate.lower()}_{metric.name}", f"{aggregate}({quote_ident(metric.name)})"
            what_tr = f"“{metric.name}” {'ortalaması' if aggregate == 'AVG' else 'toplamı'} hesaplandı"
            what_en = f"Computed the {'average' if aggregate == 'AVG' else 'total'} of “{metric.name}”"
        elif distinct:
            alias, expression = f"farkli_{distinct.name}", f"COUNT(DISTINCT {quote_ident(distinct.name)})"
            what_tr, what_en = f"Farklı “{distinct.name}” değerleri sayıldı", f"Counted distinct “{distinct.name}” values"
        else:
            alias, expression = "kayit_sayisi", "COUNT(*)"
            what_tr, what_en = "Kayıtlar sayıldı", "Counted rows"
        if by_column:
            group = quote_ident(by_column.name)
            order = direction or "DESC"
            sql = f"SELECT {group}, {expression} AS {quote_ident(alias)} FROM {source}{condition} GROUP BY {group} ORDER BY {quote_ident(alias)} {order}"
            what_tr += f"; “{by_column.name}” sütununa göre gruplandı"
            what_en += f"; grouped by “{by_column.name}”"
        elif sort or direction:
            reject("tek bir sonuç sıralanamaz; hangi sütuna göre gruplanacağını belirt.")
        else:
            sql = f"SELECT {expression} AS {quote_ident(alias)} FROM {source}{condition}"
    elif superlative:
        column, order = superlative
        if column and by_column and column is not by_column:
            reject("hem gruplama hem en yüksek/en düşük isteği desteklenmiyor.")
        column = column or by_column
        if not column or not column.numeric or sort or direction:
            reject("en yüksek/en düşük için sayısal bir sütun eşleşmedi.")
        ident, function = quote_ident(column.name), "MAX" if order == "DESC" else "MIN"
        word_tr, word_en = ("en yüksek", "highest") if order == "DESC" else ("en düşük", "lowest")
        if limit is not None:
            sql = f"SELECT * FROM {source}{condition} ORDER BY {ident} {order} LIMIT {limit}"
            what_tr, what_en = f"“{column.name}” değeri {word_tr} {limit} kayıt listelendi", f"Listed the {limit} rows with the {word_en} “{column.name}”"
        elif named:
            sql = f"SELECT * FROM {source}{condition}{' AND' if where else ' WHERE'} {ident} = (SELECT {function}({ident}) FROM {source}{condition})"
            what_tr, what_en = f"“{column.name}” değeri {word_tr} olan kayıtlar listelendi", f"Listed the rows with the {word_en} “{column.name}”"
        else:
            sql = f"SELECT {function}({ident}) AS {quote_ident(function.lower() + '_' + column.name)} FROM {source}{condition}"
            what_tr, what_en = f"{word_tr} “{column.name}” değeri bulundu", f"Found the {word_en} “{column.name}”"
    else:
        if by_column and not (sort or direction):
            reject("gruplanan kayıtlar için sayı, toplam veya ortalama iste ya da \"sırala\" de.")
        if (sort or direction) and not by_column:
            reject("hangi sütuna göre sıralanacağı anlaşılamadı.")
        if not (listing or sort or where or limit is not None):
            reject("neyi listelemek, saymak veya hesaplamak istediğin anlaşılamadı.")
        selected = ", ".join(quote_ident(c.name) for c in projection) or "*"
        sql = f"SELECT {selected} FROM {source}{condition}"
        names = ", ".join(c.name for c in projection)
        what_tr = f"Kayıtların {names} bilgisi listelendi" if projection else "Kayıtlar listelendi"
        what_en = f"Listed {names} for the rows" if projection else "Listed rows"
        if by_column:
            order = direction or "ASC"
            sql += f" ORDER BY {quote_ident(by_column.name)} {order}"
            what_tr += f"; “{by_column.name}” sütununa göre {'azalan' if order == 'DESC' else 'artan'} sıralandı"
            what_en += f"; sorted by “{by_column.name}” {'descending' if order == 'DESC' else 'ascending'}"
        if limit is not None:
            sql += f" LIMIT {limit}"
            what_tr += f"; ilk {limit} kayıt alındı"
            what_en += f"; first {limit} rows only"
    if what_tr[0] == "e":  # "en yüksek ..."
        what_tr = "E" + what_tr[1:]
    filter_tr = "Filtre: " + "; ".join(tr) + "." if tr else "Filtre uygulanmadı."
    filter_en = "Filter: " + "; ".join(en) + "." if en else "No filter applied."
    return {"sql": sql, "explanation": {"tr": " ".join([what_tr + ".", filter_tr, *notes_tr]),
                                        "en": " ".join([what_en + ".", filter_en, *notes_en])}}
