"""Which payments would be refused because of the postal address? And what is missing?

Usage: python check.py payments.xml      (pacs.008 or pain.001)
Rule used: SWIFT CBPR+, 14 November 2026. Town and country are mandatory in their own fields;
at most 2 free lines of 70 characters can stay next to them (hybrid address).
The file is only read. A proposal is a proposal: a person confirms it.
"""
import csv, os, re, sys, unicodedata
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = {"SUISSE": "CH", "SCHWEIZ": "CH", "SVIZZERA": "CH", "DEUTSCHLAND": "DE", "ALLEMAGNE": "DE", "ITALIA": "IT",
         "ITALIE": "IT", "ESPANA": "ES", "ESPAGNE": "ES", "OSTERREICH": "AT", "AUTRICHE": "AT", "UK": "GB", "USA": "US",
         "ROYAUME UNI": "GB", "ETATS UNIS": "US", "BELGIQUE": "BE", "BELGIE": "BE", "PAYS BAS": "NL", "NEDERLAND": "NL"}


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def load():
    towns, countries = {}, dict(LOCAL)
    with open(os.path.join(HERE, "data", "towns.csv"), encoding="utf-8") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: -int(r["population"]))      # same name twice: the larger town
    for r in rows:
        for n in (r["name"], r["ascii"]):
            towns.setdefault(r["country"], {}).setdefault(key(n), r["name"])
    for r in rows:                                    # Genève, Genf, Ginevra; never replaces an official name
        for n in r["other_names"].split("|"):
            towns[r["country"]].setdefault(key(n), r["name"])
    with open(os.path.join(HERE, "data", "countries.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            countries[key(r["name"])] = r["code"]
            countries[r["code"]] = r["code"]
    return towns, countries


def propose(lines, ctry, towns, countries):
    """(town, country, reason). town or country is None when the text does not settle it."""
    words = [w for l in lines for w in key(l).split() + ["|"]][:-1]
    if not ctry:
        last = key(lines[-1]).split()
        for n in range(min(4, len(last)), 0, -1):
            c = countries.get(" ".join(last[-n:]))
            if c:
                ctry = c
                words = words[:-n]
                break
    if not ctry:
        return None, None, "no country in the text: ask the client"
    found = []
    known = towns.get(ctry, {})
    i = 0
    while i < len(words):
        for n in range(min(5, len(words) - i), 0, -1):
            t = known.get(" ".join(words[i:i + n]))
            if t:
                before = words[i - 1] if i else ""
                found.append((t, bool(re.search(r"\d", before)) and len(before) > 2, i + n))
                i += n - 1
                break
        i += 1
    if not found:
        return None, ctry, "town not recognised: ask the client"
    after_code = {t for t, code, _ in found if code}
    if len(after_code) == 1:
        return after_code.pop(), ctry, "town written after a postcode"
    if any(re.fullmatch(r"\d{4,6}", w) for w in words[:-1]):
        return None, ctry, "unknown town after the postcode: ask the client"      # not the town of the street name
    if len({t for t, _, _ in found}) == 1:
        return found[0][0], ctry, "only one known town in the text"
    return None, ctry, "several possible towns: ask the client"


def local(e):
    return e.tag.rsplit("}", 1)[-1]


def addresses(root):
    """(payment reference, party, name, address element or None) for every debtor and creditor."""
    for tx in root.iter():
        if local(tx) not in ("CdtTrfTxInf", "PmtInf"):
            continue
        ref = next((x.text for x in tx.iter() if local(x) == ("EndToEndId" if local(tx) == "CdtTrfTxInf" else "PmtInfId")), "?")
        for p in tx:
            if local(p) in ("Dbtr", "Cdtr", "UltmtDbtr", "UltmtCdtr"):
                name = next((x.text for x in p if local(x) == "Nm"), "")
                yield ref, local(p), name, next((x for x in p if local(x) == "PstlAdr"), None)


def check(root, towns, countries):
    out = []
    for ref, party, name, a in addresses(root):
        if a is None:
            continue                                  # no address at all: another rule, not checked here
        f = {local(x): (x.text or "").strip() for x in a if local(x) != "AdrLine"}
        lines = [(x.text or "").strip() for x in a if local(x) == "AdrLine" and (x.text or "").strip()]
        town, ctry = f.get("TwnNm"), f.get("Ctry")
        if town and ctry:
            if len(lines) > 2 or any(len(l) > 70 for l in lines):
                out.append((ref, party, name, "too many or too long free lines", town, ctry, "shorten"))
            continue
        t, c, why = propose(lines, ctry, towns, countries) if lines else (None, ctry, "town missing: ask the client")
        out.append((ref, party, name, "town or country not in its own field", town or t, ctry or c, why))
    return out


if __name__ == "__main__":
    T, C = load()
    rows = check(ET.parse(sys.argv[1]).getroot(), T, C)
    print(f"{len(rows)} address(es) that would be refused")
    for r in rows:
        print(" | ".join(str(x) if x else "-" for x in r))
