"""Reeglid, mida kasutavad nii 2022-2025 kui ka 2026. aasta andmed."""
import pandas as pd

VEERUD = ["juhtumi id", "kuupäev", "kellaaeg", "nädalapäev", "situatsioon", "kahju_suurus", "isikukahju",
          "x_koord", "y_koord", "maakond", "omavalitsus", "asula", "väljavõtte kuupäev"]

def ryhm(s):
    if pd.isna(s): return "Muu või määramata"
    if s.startswith(("Parkimiskohal", "Pargitud", "Parklas")): return "Parkimine"
    if s in ("Jalakäijale otsasõit", "Jalgratturile otsasõit"): return "Jalakäijale või jalgratturile otsasõit"
    if s == "Tagant otsasõit": return "Tagant otsasõit"
    if s == "Kokkupõrge ristuval teel liikujaga": return "Kokkupõrge ristuval teel"
    if s in ("Kokkupõrge vastassuunda kaldumisel", "Kokkupõrge pöördel vastutulijaga"): return "Kokkupõrge vastutulijaga"
    if s == "Teelt väljasõit": return "Teelt väljasõit"
    return "Muu või määramata"

def ryhmad(d):
    """Iga olukorra osakaal kõigist (pn) ja isikukahjuga (pv) juhtumitest."""
    n, v = len(d), int(d.vigastus.sum())
    g = d.groupby("ryhm").vigastus.agg(["size", "sum"])
    return [dict(nimi=k, n=int(r["size"]), v=int(r["sum"]), pn=r["size"] / n * 100, pv=r["sum"] / v * 100 if v else 0)
            for k, r in g.iterrows()]
