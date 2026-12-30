"""20,000 INVENTED free-text addresses built from real town names. How often is the proposal right?"""
import csv, json, random
from check import load, propose, key
T, C = load(); r = random.Random(11)
rows = [x for x in csv.DictReader(open("data/towns.csv", encoding="utf-8")) if x["country"] in ("CH","DE","FR","IT","AT","ES","BE","NL","GB","US","PT","PL","SE","DK","SG","AE","BR","IN","TR","MA")]
by = {}
for x in rows: by.setdefault(x["country"], []).append(x)
W = {c: [int(x["population"]) ** .5 for x in v] for c, v in by.items()}
name = {x["code"]: x["name"] for x in csv.DictReader(open("data/countries.csv", encoding="utf-8"))}
ST = {"FR": "Rue", "CH": "Rue", "BE": "Rue", "MA": "Rue", "DE": "Strasse", "AT": "Strasse", "IT": "Via", "ES": "Calle", "PT": "Rua", "BR": "Rua"}
def one():
    c = r.choice(list(by)); t = r.choices(by[c], W[c])[0]; other = r.choices(by[c], W[c])[0]["name"]
    s = ST.get(c, "Street"); street = r.choice([other, "Central", "Station", "Victor Hugo", "Garibaldi"])      # « Rue de Lausanne » in Geneva is common
    line1 = f"{s} {street} {r.randrange(1, 200)}"; k = r.random(); code = str(r.randrange(1000, 99999))
    town = t["name"] if r.random() < .7 else t["ascii"].upper()
    if k < .45: kind, l = "postcode and country", [line1, f"{code} {town}", name[c]]
    elif k < .60: kind, l = "postcode and country", [line1, f"{code} {town} {c}"]
    elif k < .75: kind, l = "no postcode", [line1, f"{town}, {name[c]}"]
    elif k < .90: kind, l = "no country", [line1, f"{code} {town}"]
    else:
        n = t["ascii"]; i = r.randrange(1, max(2, len(n) - 1)); kind, l = "town misspelt", [line1, f"{code} {n[:i]+n[i+1:]}", name[c]]
    return kind, l, t["name"], c
res = {}
for _ in range(20000):
    kind, l, t, c = one(); pt, pc, _w = propose(l, None, T, C); a = res.setdefault(kind, dict(n=0, right=0, wrong=0, asks=0)); a["n"] += 1
    if pt and pc: a["right" if (key(pt), pc) == (key(t), c) else "wrong"] += 1
    else: a["asks"] += 1
tot = {k: sum(a[k] for a in res.values()) for k in ("n", "right", "wrong", "asks")}
for a in list(res.values()) + [tot]:
    for k in ("right", "wrong", "asks"): a[k + "_pct"] = round(100 * a[k] / a["n"], 1)
json.dump(dict(by_kind=res, total=tot), open("results.json", "w"), indent=1); print(json.dumps(dict(by_kind=res, total=tot), indent=1))
