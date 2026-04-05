"""
veri_deposu.py
Aylık verileri JSON dosyasında biriktirir.
Her ay çalıştırıldığında o ayın verisi eklenir/güncellenir.
"""

import json
import os
from config import RAPOR_YILI

DEPO_DOSYA = "ay_verileri.json"

PAZARYERLERI = ["Trendyol", "Hepsiburada", "Amazon", "n11", "Pazarama", "İdefix", "Shopify"]

EKSTRA_GIDERLER = ["Paketleme Gideri", "Reklam Gideri", "Bağkur", "Gelir Vergisi"]


def _bos_ay():
    pazar = {p: {"ciro": 0.0, "alis": 0.0, "kargo": 0.0, "komisyon": 0.0, "diger": 0.0, "sabit": 0.0} for p in PAZARYERLERI}
    ekstra = {e: 0.0 for e in EKSTRA_GIDERLER}
    return {"pazaryeri": pazar, "ekstra_gider": ekstra}


def depo_yukle():
    if not os.path.exists(DEPO_DOSYA):
        return {}
    with open(DEPO_DOSYA, "r", encoding="utf-8") as f:
        return json.load(f)


def depo_kaydet(depo):
    with open(DEPO_DOSYA, "w", encoding="utf-8") as f:
        json.dump(depo, f, ensure_ascii=False, indent=2)


def ay_verisi_guncelle(ay, yil, sonuclar):
    """
    Hesaplanan sipariş sonuçlarından aylık özeti çıkarır ve depoya kaydeder.
    """
    depo = depo_yukle()
    yil_str = str(yil)
    ay_str  = str(ay)

    if yil_str not in depo:
        depo[yil_str] = {}

    ay_data = _bos_ay()

    gecerli = [s for s in sonuclar if not s["hata"]]
    for s in gecerli:
        p = s["pazaryeri"]
        if p not in ay_data["pazaryeri"]:
            ay_data["pazaryeri"][p] = {"ciro": 0.0, "alis": 0.0, "kargo": 0.0, "komisyon": 0.0, "diger": 0.0, "sabit": 0.0}
        ay_data["pazaryeri"][p]["ciro"]     += s["toplam_satis"]
        ay_data["pazaryeri"][p]["alis"]     += s["alis_maliyeti"]
        ay_data["pazaryeri"][p]["kargo"]    += s["kargo_gider"]
        ay_data["pazaryeri"][p]["komisyon"] += s["komisyon_gider"]
        ay_data["pazaryeri"][p]["diger"]    += s["diger_gider"]
        ay_data["pazaryeri"][p]["sabit"]    += s["sabit_gider"]

    # Mevcut ekstra giderleri koru (kullanıcı elle doldurmuş olabilir)
    if ay_str in depo.get(yil_str, {}):
        ay_data["ekstra_gider"] = depo[yil_str][ay_str].get("ekstra_gider", ay_data["ekstra_gider"])

    depo[yil_str][ay_str] = ay_data
    depo_kaydet(depo)
    print(f"[✓] {yil} / Ay {ay} verisi kaydedildi.")
    return depo