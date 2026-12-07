"""Readable product titles and filter groups for the shop, from the warehouse names.

The warehouse names are supplier codes ("LDE A60 7W100LM/W 865 E27 100X1 MVNOSRAM"). nice() turns them into
"LED-лампа A60, 7 Вт, E27, 6500 K" in RU / UZ / EN, using tools/shop_naming.json. The same rules run in the
browser (shop/index.html, function nice); keep the two in step. Nothing is invented: every part of a title is
read from the warehouse name, and a name the rules do not recognise is shown as it is.
"""
import json
import re
from pathlib import Path

NAMING = json.loads((Path(__file__).resolve().parent / "shop_naming.json").read_text(encoding="utf-8"))
VOLT = {"ru": "В", "uz": "V", "en": "V"}


def _dec(s, lang):
    return s.replace(".", ",") if lang != "en" else s.replace(",", ".")


def _osram_type(p):
    series = (p.get("series") or "").strip()
    if re.search(r"\bPDL", p["name"].upper()) or "pendant" in p["name"].lower():
        return "pendant"
    if series in NAMING["osramSeries"]:
        return NAMING["osramSeries"][series]
    low = p["name"].lower()
    for word, key in NAMING["englishTypes"]:
        if word in low:
            return key
    return "luminaire"


def _osram(p, lang):
    name = p["name"]
    up = name.upper()
    series = (p.get("series") or "").strip()
    key = _osram_type(p)
    title = NAMING["types"][key][lang]
    model = ""
    if series == "LVSTICK":
        model = "Stick"
    else:
        m = re.search(r"\b(A\d{2}|R\d{2,3}|RECT|SQ\d{2,3})\b", up)
        if m:
            model = m.group(1)
        if series == "LV DL SLIM":
            model = ("Slim " + model).strip()
    if key == "panel" and re.search(r"\b0606\b|\b600\b", up):
        model = "600×600"
    specs = []
    m = re.search(r"(\d)\*(\d+(?:[.,]\d+)?)\s?W(?![A-Z])", up)
    if m:
        specs.append(f"{m.group(1)}×{_dec(m.group(2), lang)} {NAMING['watt'][lang]}")
    else:
        m = re.search(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s?W(?![A-Z])", up)
        if m:
            specs.append(f"{_dec(m.group(1), lang)} {NAMING['watt'][lang]}")
    if key == "driver":
        m = re.search(r"\b(\d+)\s?V\b", up.split(",")[-1]) or re.search(r"\s(\d+)\s?V\b", up)
        if m:
            specs.insert(0, f"{m.group(1)} {VOLT[lang]}")
    m = re.search(r"\b(E27|E14|GU10)\b", up)
    if m:
        specs.append(m.group(1))
    if re.search(r"\bTRI\b", up):
        specs.append("3 CCT")
    else:
        m = re.search(r"\b(\d{4})\s?K\b", up)
        if m:
            specs.append(f"{m.group(1)} K")
        else:
            m = re.search(r"(?:^|[\s/W])([789])(\d{2})(?=[\s/]|$)", up)
            if m:
                specs.append(f"{int(m.group(2)) * 100} K")
    m = re.search(r"\bIP\d{2}\b", up)
    if m:
        specs.append(m.group(0))
    m = re.search(r"\b(WT|BK|WD|GY)(?:RD)?\b", up)
    if m:
        specs.append(NAMING["colours"][m.group(1)][lang])
    m = re.search(r"\b(\d(?:[.,]\d)?)\s?M\b", up)
    if m and key == "batten":
        specs.append(f"{_dec(m.group(1), lang)} {NAMING['metre'][lang]}")
    m = re.search(r",\s*(\d+)\s*m\b", name)
    if m and key == "strip":
        specs.append(f"{m.group(1)} {NAMING['metre'][lang]}")
    head = f"{title} {model}".strip()
    return ", ".join([head] + specs), NAMING["types"][key][lang]


def _strip_code(p):
    name = p["name"].strip()
    code = (p.get("code") or "").strip()
    if code and name.upper().startswith(code.upper()):
        name = name[len(code):]
    else:
        name = re.sub(r"^[A-Z0-9][A-Z0-9-]*\d[A-Z0-9-]*\s+", "", name)
    return name.strip(" -,–") or p["name"]


def slug_text(p):
    """Words for a new product URL: brand, English title, article."""
    return " ".join(x for x in (p.get("brand"), nice(p, "en")[0], p.get("code")) if x)


def nice(p, lang):
    """(title, group label) of a product in one language."""
    brand = (p.get("brand") or "").strip()
    series = (p.get("series") or "").strip()
    groups = NAMING["groups"]
    if brand.upper() == "OSRAM" or (p.get("category") or "").strip().lower() == "led":
        return _osram(p, lang)
    if brand.upper() == "TICA":
        for prefix, labels in NAMING["tica"]:
            if p["name"].startswith(prefix):
                rest = p["name"][len(prefix):].strip()
                title = (labels[lang] + " " + rest).strip()
                return title, (groups.get(series) or {}).get(lang) or series or groups["__none__"][lang]
        return p["name"], (groups.get(series) or {}).get(lang) or series or groups["__none__"][lang]
    title = _strip_code(p)
    if not series:
        return title, (groups["__simon__"][lang] if brand.lower() == "simon" else groups["__none__"][lang])
    return title, (groups.get(series) or {}).get(lang) or series
