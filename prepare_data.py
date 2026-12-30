"""Builds data/towns.csv and data/countries.csv from GeoNames (cities5000.txt, countryInfo.txt, CC BY 4.0)."""
import csv, sys, unicodedata
towns, info = sys.argv[1:3]
latin = lambda n: all(not x.isalpha() or "LATIN" in unicodedata.name(x, "") for x in n)
with open(towns, encoding="utf-8") as f, open("data/towns.csv", "w", encoding="utf-8", newline="") as o:
    w = csv.writer(o); w.writerow(["name", "ascii", "country", "population", "other_names"])
    for l in f:
        c = l.split("\t")
        if c[7] != "PPLX":   # PPLX = district of a town, not a town
            w.writerow([c[1], c[2], c[8], c[14], "|".join(n for n in c[3].split(",") if len(n) > 3 and latin(n))])
with open(info, encoding="utf-8") as f, open("data/countries.csv", "w", encoding="utf-8", newline="") as o:
    w = csv.writer(o); w.writerow(["code", "name"])
    for l in f:
        if not l.startswith("#"):
            c = l.split("\t"); w.writerow([c[0], c[4]])
