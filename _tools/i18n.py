"""BG -> EN site builder. Takes the generated Bulgarian HTML pages, translates every text unit through
the dictionary in _tools/data/en/*.json (BG string -> EN string), fixes paths/meta and writes /en/.
A missing translation is reported (never guessed). Usage: called from gen_site.main(); or `python3 _tools/i18n.py todo`."""
import os, re, json, glob, sys, html as _html
from bs4 import BeautifulSoup, NavigableString, Comment, Tag

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
SITE = "https://bosstore.bg"
CYR = re.compile(r"[Ѐ-ӿ]")
BLOCK = {"p","li","ul","ol","div","section","article","header","footer","main","nav","aside","table","thead","tbody","tfoot","tr","td","th","h1","h2","h3","h4","h5","h6","form","label","button","dl","dt","dd","figure","figcaption","blockquote","body","html","head"}
OPAQUE = {"svg","iframe","input","select","textarea","video","canvas"}
SKIP = {"script","style","svg","noscript"}
ATTRS = ("alt","title","aria-label","placeholder","data-title")
SHARED = r"(?:assets/|produkti/img/|favicon\.svg|favicon\.ico|apple-touch-icon\.png|icon-\d+\.png)"

def norm(s): return re.sub(r"\s+", " ", s).strip()

# ---------- dictionary ----------
def load_dict():
    d = {}
    for f in sorted(glob.glob(ROOT + "_tools/data/en/*.json")):
        d.update(json.load(open(f, encoding="utf-8")))
    return d

TEMPLATES = []   # (regex, replacement) — filled from data/en/templates.json  [[pattern, repl], ...]
def load_templates():
    f = ROOT + "_tools/data/en/_templates.json.tpl"
    return [(re.compile(a), b) for a, b in json.load(open(f, encoding="utf-8"))] if os.path.exists(f) else []

class Tr:
    def __init__(self):
        self.d = load_dict(); self.t = load_templates(); self.missing = {}
    def lookup(self, k, ctx=""):
        if k in self.d: return self.d[k]
        for rx, rep in self.t:
            m = rx.match(k)
            if m: return rx.sub(rep, k)
        r = self.rule(k, ctx)
        if r is not None: return r
        self.missing.setdefault(k, ctx)
        return None
    def __call__(self, key, ctx="", attr=False):
        if attr:
            r = self.lookup(norm(_html.escape(key, quote=False)), ctx)
            return None if r is None else _html.unescape(r)
        return self.lookup(norm(key), ctx)
    def rule(self, k, ctx):
        def sub(x):
            return self.lookup(x, ctx)
        m = re.match(r"^Код: (.*)$", k)
        if m: return "Code: " + m.group(1)
        m = re.match(r"^(\d+) продукт(?:а)?$", k)
        if m: n = int(m.group(1)); return f"{n} product" + ("" if n == 1 else "s")
        m = re.match(r'^(.+?)(<span class="group-count">\d+</span>)$', k)
        if m:
            t = sub(m.group(1)); return None if t is None else t + m.group(2)
        m = re.match(r"^(.+?)<br/><span>(.+)</span>$", k)
        if m:
            a, b = sub(m.group(1)), sub(m.group(2)); return None if a is None or b is None else f"{a}<br/><span>{b}</span>"
        m = re.match(r"^Категории: (.+)\. Общо (\d+) продукта\.$", k)
        if m:
            parts = [sub(x) for x in m.group(1).split(", ")]
            if None in parts: return None
            n = int(m.group(2)); return f"Categories: {', '.join(parts)}. {n} product{'' if n == 1 else 's'} in total."
        m = re.match(r"^(.+) — (\d+) продукта в каталога на Босстор, Пловдив\.$", k)
        if m:
            t = sub(m.group(1)); n = int(m.group(2)); return None if t is None else f"{t} — {n} product{'' if n == 1 else 's'} in the Bosstore catalog, Plovdiv."
        for lab, en in (("Производител", "Manufacturer"), ("Код на продукта", "Product code"), ("Категория", "Category")):
            m = re.match(r"^<span>%s</span><span>(.*)</span>$" % lab, k)
            if m:
                v = m.group(1)
                if CYR.search(v):
                    v = sub(v)
                    if v is None: return None
                return f"<span>{en}</span><span>{v}</span>"
        m = re.match(r"^(.+) \| Босстор Пловдив$", k)
        if m:
            t = sub(m.group(1)); return None if t is None else t + " | Bosstore Plovdiv"
        m = re.match(r"^(.+) \| Босстор$", k)
        if m:
            t = sub(m.group(1)); return None if t is None else t + " | Bosstore"
        return None

# ---------- unit walker ----------
def has_block(el): return any(isinstance(c, Tag) and c.name in BLOCK for c in el.descendants)
def has_opaque(el): return any(isinstance(c, Tag) and c.name in OPAQUE for c in el.descendants)

def translate_soup(soup, tr, ctx="", skip_head=False):
    # attributes
    for el in soup.find_all(True):
        if el.name in SKIP: continue
        for a in ATTRS:
            v = el.get(a)
            if isinstance(v, str) and CYR.search(v):
                t = tr(v, ctx + f" @{el.name}[{a}]", attr=True)
                if t is not None: el[a] = t
        if skip_head and el.name == "meta": continue
        if el.name == "meta" and el.get("content") and CYR.search(el["content"]) and (el.get("name") in ("description",) or str(el.get("property","")).startswith("og:")):
            t = tr(el["content"], ctx + " @meta", attr=True)
            if t is not None: el["content"] = t
    def unit(el):
        key = norm(el.decode_contents())
        t = tr(key, ctx + f" <{el.name}>")
        if t is not None:
            el.clear(); el.append(BeautifulSoup(t, "html.parser"))
    def walk(el):
        if not isinstance(el, Tag) or el.name in SKIP: return
        if skip_head and el.name == "title": return
        if not CYR.search(el.get_text()): return
        if el.name not in ("html","head","body","nav") and not has_block(el) and not has_opaque(el):
            unit(el); return
        for c in list(el.children):
            if isinstance(c, Comment): continue
            if isinstance(c, NavigableString):
                if CYR.search(c):
                    t = tr(str(c), ctx + " #text")
                    if t is not None:
                        lead = " " if str(c)[:1].isspace() else ""; trail = " " if str(c)[-1:].isspace() else ""
                        c.replace_with(NavigableString(lead + _html.unescape(t) + trail))
            else: walk(c)
    walk(soup)

# ---------- page-level helpers ----------
GLOBE = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg>'
def langsw(lang, href):
    if lang == "bg":   # page is Bulgarian -> link to English
        return f'<a class="lang-switch" href="{href}" hreflang="en" lang="en" title="English" aria-label="English version">{GLOBE}<span>EN</span></a>'
    return f'<a class="lang-switch" href="{href}" hreflang="bg" lang="bg" title="Български" aria-label="Версия на български">{GLOBE}<span>BG</span></a>'
LS_RX = re.compile(r'<a class="lang-switch"[^>]*>.*?</a>', re.S)

def alternates(rel):
    r = "" if rel == "index.html" else rel
    en = "en/" + ("" if rel == "index.html" else rel)
    return (f'<link rel="alternate" hreflang="bg" href="{SITE}/{r}"/><link rel="alternate" hreflang="en" href="{SITE}/{en}"/>'
            f'<link rel="alternate" hreflang="x-default" href="{SITE}/{r}"/>')
ALT_RX = re.compile(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"\s*/>')

def pre_of(rel): return "../" if rel.startswith("produkti/") else ""

def finalize_bg(h, rel):
    p = pre_of(rel)
    h = LS_RX.sub(lambda m: langsw("bg", p + "en/" + ("" if rel == "index.html" else rel)), h, count=1)
    h = ALT_RX.sub("", h)
    h = re.sub(r'(<link rel="canonical"[^>]*/>)', lambda m: m.group(1) + alternates(rel), h, count=1)
    h = re.sub(r'data-assets="[^"]*"', "", h)
    return h

def title_case_fix(h): return h

# ---------- EN pages ----------
def trunc(txt, n=155):
    return (txt[:n].rsplit(" ", 1)[0] + "…") if len(txt) > n else txt

def make_en(h_bg, rel, tr):
    soup = BeautifulSoup(h_bg, "html.parser")
    # product page: build title/meta from translated parts (generated, not looked up)
    is_prod = rel.startswith("produkti/")
    translate_soup(soup, tr, rel, skip_head=is_prod)
    if is_prod:
        name = norm(soup.find("h1").get_text())
        title = (name if len(name) <= 62 else name[:62].rsplit(" ", 1)[0] + "…") + " | Bosstore"
        dsc = soup.select_one(".pd-desc"); plain = norm(dsc.get_text(" ")) if dsc else ""
        desc = trunc(plain) if plain else f"{name} — Bosstore, Plovdiv."
        soup.title.string = title
        for m in soup.find_all("meta"):
            if m.get("name") == "description" or m.get("property") == "og:description": m["content"] = desc
            if m.get("property") == "og:title": m["content"] = title
        for sc in soup.find_all("script", type="application/ld+json"):
            ld = json.loads(sc.string); ld["name"] = name; ld["description"] = desc
            b = ld.get("brand")
            if isinstance(b, dict) and re.search("[А-Яа-я]", b.get("name", "")): b["name"] = tr(b["name"], "brand") or b["name"]
            sc.string = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    p = pre_of(rel)
    soup.html["lang"] = "en"
    for m in soup.find_all("meta"):
        if m.get("property") == "og:locale": m["content"] = "en_US"
        if m.get("property") == "og:site_name": m["content"] = "Bosstore"
        if m.get("property") == "og:url" and m.get("content", "").startswith(SITE + "/"):
            m["content"] = SITE + "/en/" + m["content"][len(SITE) + 1:]
    for l in soup.find_all("link"):
        if l.get("rel") == ["canonical"] and l.get("href", "").startswith(SITE + "/"):
            l["href"] = SITE + "/en/" + l["href"][len(SITE) + 1:]
    # search form
    f = soup.select_one("form.nav-search")
    if f is not None:
        f["data-assets"] = "../" + f.get("data-root", ""); f["data-lang"] = "en"
    # lang switch -> BG counterpart
    ls = soup.select_one("a.lang-switch")
    if ls is not None:
        ls.replace_with(BeautifulSoup(langsw("en", p + "../" + ("" if rel == "index.html" else rel)), "html.parser"))
    # hreflang alternates
    for l in soup.find_all("link", rel="alternate"):
        if l.get("hreflang"): l.decompose()
    can = soup.find("link", rel="canonical")
    if can is not None:
        frag = BeautifulSoup(alternates(rel), "html.parser")
        for l in reversed(list(frag.find_all("link"))): can.insert_after(l)
    h = str(soup)
    h = h.replace("hl=bg", "hl=en")
    # shared resources live one level up
    h = re.sub(r'(["\'(])((?:\.\./)*)(%s)' % SHARED, lambda m: m.group(1) + "../" + m.group(2) + m.group(3), h)
    if rel.startswith("produkti/"):   # relative gallery/thumb images of product pages
        h = re.sub(r'((?:src|href|srcset|data-[a-z-]+)=")img/', r'\1../../produkti/img/', h)
    return h

def write_search_en(tr):
    raw = open(ROOT + "assets/search.js", encoding="utf-8").read()
    data = json.loads(raw[raw.index("=") + 1:].rstrip().rstrip(";"))
    out = []
    for name, mfr, code, f, cats in data:
        n = (tr(name, "search name") if re.search("[А-Яа-я]", name) else name) or name
        cs = "|".join((tr(c, "search cat") or c) for c in cats.split("|"))
        out.append([n, mfr, code, f, cs])
    open(ROOT + "assets/search-en.js", "w", encoding="utf-8").write("window.BOSS_SEARCH=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";")

def collect_pages():
    out = []
    for f in sorted(glob.glob(ROOT + "*.html")): out.append(os.path.basename(f))
    for f in sorted(glob.glob(ROOT + "produkti/*.html")): out.append("produkti/" + os.path.basename(f))
    return out

def build_all(strict=False):
    tr = Tr(); pages = collect_pages(); os.makedirs(ROOT + "en/produkti", exist_ok=True)
    for rel in pages:
        src = open(ROOT + rel, encoding="utf-8").read()
        bg = finalize_bg(src, rel)
        if bg != src: open(ROOT + rel, "w", encoding="utf-8").write(bg)
        open(ROOT + "en/" + rel, "w", encoding="utf-8").write(make_en(bg, rel, tr))
    return tr

if __name__ == "__main__":
    tr = build_all()
    todo = tr.missing
    json.dump(todo, open(ROOT + "_tools/data/en_todo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("pages:", len(collect_pages()), "missing units:", len(todo), "chars:", sum(len(k) for k in todo))
