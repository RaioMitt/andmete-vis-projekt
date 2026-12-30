"""Laeb LKF-i 2026. aasta juhtumid alla ja uuendab faili site/andmed_2026.js.

Kui allalaadimine ebaõnnestub või andmed ei läbi kontrolli, jääb viimane
toimiv seis alles ja skript lõpetab veakoodiga.
"""
import io, json, sys, time, urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd
from yhine import VEERUD, ryhm, ryhmad

AASTA = 2026
URL = f"https://kaart.lkf.ee/accident/export/{AASTA}"
JUUR = Path(__file__).resolve().parent.parent
VALJUND = JUUR / f"site/andmed_{AASTA}.js"
EESLIIDE = "window.JOOKSEV="
PUUDULIK_PAEVI = 45   # kuu on puudulik, kui selle lõpust on möödas vähem päevi

def lae(katseid=3):
    for i in range(katseid):
        try:
            with urllib.request.urlopen(URL, timeout=120) as r: return r.read()
        except OSError as e:
            print(f"Katse {i + 1}/{katseid} ebaõnnestus: {e}", file=sys.stderr)
            if i + 1 == katseid: raise
            time.sleep(15 * (i + 1))

def vana_arv():
    if not VALJUND.exists(): return 0
    return json.loads(VALJUND.read_text(encoding="utf-8")[len(EESLIIDE):-1])["n"]

def kontrolli(sisu, vana):
    d = pd.read_csv(io.BytesIO(sisu), sep=";", encoding="utf-8-sig")
    if list(d.columns) != VEERUD: raise ValueError(f"Veerud on muutunud: {list(d.columns)[:5]}")
    if not len(d): raise ValueError("Fail on tühi")
    if d["juhtumi id"].duplicated().any(): raise ValueError("Failis on korduvaid juhtumeid")
    if not d.kuupäev.str.startswith(str(AASTA)).all(): raise ValueError("Failis on vale aasta juhtumeid")
    if not d.isikukahju.isin(["Jah", "Ei"]).all(): raise ValueError("Isikukahju väärtused on muutunud")
    if len(d) < 0.95 * vana: raise ValueError(f"Juhtumeid on liiga vähe: {len(d)}, varem {vana}")
    return d

def koonda(d, nyyd):
    d = d.assign(vigastus=d.isikukahju.eq("Jah"), ryhm=d.situatsioon.map(ryhm))
    kuu = d.kuupäev.str[5:7].astype(int)
    tana = pd.Timestamp(nyyd.date())
    kuud = []
    for m in range(1, 13):
        algus = pd.Timestamp(AASTA, m, 1)
        if algus > tana: break
        lopp = algus + pd.offsets.MonthEnd(0)
        kuud.append(dict(n=int((kuu == m).sum()), puudulik=bool((tana - lopp).days < PUUDULIK_PAEVI)))
    return dict(aasta=AASTA, n=len(d), v=int(d.vigastus.sum()), ryhmad=ryhmad(d), kuud=kuud,
                viimane=str(d.kuupäev.max()), uuendatud=nyyd.strftime("%d.%m.%Y kell %H:%M"))

def main():
    try:
        sisu = lae()
        d = kontrolli(sisu, vana_arv())
    except Exception as e:
        print(f"UUENDAMATA, vana seis jääb alles: {e}", file=sys.stderr)
        return 1
    out = koonda(d, datetime.now(ZoneInfo("Europe/Tallinn")))
    toor = JUUR / "data/jooksev"; toor.mkdir(parents=True, exist_ok=True)
    (toor / f"lkf_{AASTA}.csv").write_bytes(sisu)
    ajutine = VALJUND.with_suffix(".tmp")
    ajutine.write_text(EESLIIDE + json.dumps(out, ensure_ascii=False) + ";", encoding="utf-8")
    ajutine.replace(VALJUND)
    print(f"Uuendatud: {out['n']} juhtumit, viimane {out['viimane']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
