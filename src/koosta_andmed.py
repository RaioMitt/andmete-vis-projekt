"""Koondab LKF-i 2022-2025 juhtumid veebilehe jaoks (site/andmed.js)."""
import json
from pathlib import Path
import pandas as pd
from yhine import ryhm, ryhmad as arvuta_ryhmad

JUUR = Path(__file__).resolve().parent.parent
AASTAD = [2022, 2023, 2024, 2025]
VAHE_KM = 4          # kaardiruudu külg
MIN_JUHTUMEID = 100  # väiksema arvuga omavalitsus jääb halliks

d = pd.concat([pd.read_csv(JUUR / f"data/raw/lkf_{a}.csv", sep=";", encoding="utf-8-sig") for a in AASTAD],
              ignore_index=True)
d["vigastus"] = d.isikukahju.eq("Jah")

d["ryhm"] = d.situatsioon.map(ryhm)
n, v = len(d), int(d.vigastus.sum())
ryhmad = arvuta_ryhmad(d)

# Kahjusumma neli klassi (LKF-i summad on ümardatud, otsmised klassid lahtised)
KLASSID = ["kuni 1000 €", "2000–4000 €", "5000–10 000 €", "alates 10 500 €"]
def klass(k):
    if k == "alla 500": return 0
    if k == "alates 10500": return 3
    k = int(k)
    return 0 if k <= 1000 else 1 if k <= 4000 else 2
d["klass"] = d.kahju_suurus.astype(str).map(klass)
kahju = {k: [int((t.klass == i).sum()) for i in range(4)] for k, t in d.groupby("ryhm")}

# Hooaeg: otsasõidud kuude kaupa, nelja aasta summa
kuu = d.kuupäev.str[5:7].astype(int)
hooaeg = {n: [int(((d.situatsioon == s) & (kuu == m)).sum()) for m in range(1, 13)]
          for n, s in (("jala", "Jalakäijale otsasõit"), ("ratas", "Jalgratturile otsasõit"))}

d["park"] = d.ryhm.eq("Parkimine")
o = d.groupby("omavalitsus").agg(n=("park", "size"), park=("park", "mean"), x=("x_koord", "median"), y=("y_koord", "median"))
kov = {k: dict(n=int(r.n), p=round(r.park * 100, 1) if r.n >= MIN_JUHTUMEID else None, x=round(r.x), y=round(r.y)) for k, r in o.iterrows()}

m = VAHE_KM * 1000
d["gx"], d["gy"] = d.x_koord // m, d.y_koord // m
ruudud = d.groupby(["gx", "gy"]).omavalitsus.agg(lambda s: s.mode()[0]).reset_index()
ruudud = [[int(a * m), int(b * m), k] for a, b, k in ruudud.itertuples(index=False)]

aastad = [dict(aasta=int(a), n=len(t), pn=t.park.mean() * 100, pv=t.park[t.vigastus].mean() * 100)
          for a, t in d.groupby(d.kuupäev.str[:4])]
out = dict(n=n, v=v, ryhmad=ryhmad, kov=kov, ruudud=ruudud, m=m, aastad=aastad, klassid=KLASSID, kahju=kahju, hooaeg=hooaeg, kuukeskmine=[round(int((kuu == m).sum()) / len(AASTAD)) for m in range(1, 13)], alla_laaditud="30.12.2026")
(JUUR / "site/andmed.js").write_text("window.ANDMED=" + json.dumps(out, ensure_ascii=False) + ";", encoding="utf-8")
print(n, v, len(ruudud)); print(pd.DataFrame(ryhmad).round(2).to_string())
