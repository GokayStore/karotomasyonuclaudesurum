"""
report_writer.py
Verileri kullanıcının mevcut 2026_Kar_Raporu.xlsx dosyasına yazar.
Formüller, renkler ve formatlar DOKUNULMAZ — sadece sayısal değerler güncellenir.
"""

from openpyxl import load_workbook
from veri_deposu import PAZARYERLERI, EKSTRA_GIDERLER, depo_yukle
from config import RAPOR_EXCEL, RAPOR_YILI

# ─── Sabit satır haritası (Excel'den tespit edildi) ─────────────────────────

# Ciro & Giderler & Kar sayfalarında pazaryeri satırları aynı
PAZAR_SATIRLARI = {
    "Trendyol":    5,
    "Hepsiburada": 6,
    "Amazon":      7,
    "n11":         8,   # Excel'de "N11" ama küçük harfe normalize edildi
    "Pazarama":    9,
    "İdefix":      10,
    "Shopify":     11,
}

# Giderler sayfası ekstra gider satırları
EKSTRA_SATIRLARI = {
    "Paketleme Gideri": 12,
    "Reklam Gideri":    13,
    "Bağkur":           14,
    "Gelir Vergisi":    15,
}

# Giderler sayfası — Detay tablo satırları
DETAY_SATIRLARI = {
    "alis":     20,
    "kargo":    21,
    "komisyon": 22,
    "diger":    23,
    "sabit":    24,
}

# Ay → Excel sütun indeksi (C=3 → Ocak, D=4 → Şubat ... N=14 → Aralık)
def _ay_col(ay_no):
    return 2 + ay_no   # ay=1 → col=3 (C), ay=12 → col=14 (N)


# ─── Veri okuma yardımcıları ────────────────────────────────────────────────

def _ciro(depo, yil, ay, pazar):
    try:
        return float(depo[str(yil)][str(ay)]["pazaryeri"].get(pazar, {}).get("ciro", 0) or 0)
    except:
        return None

def _gider_toplam(depo, yil, ay, pazar):
    try:
        d = depo[str(yil)][str(ay)]["pazaryeri"].get(pazar, {})
        return sum(float(d.get(k, 0) or 0) for k in ["alis","kargo","komisyon","diger","sabit"])
    except:
        return None

def _kar(depo, yil, ay, pazar):
    c = _ciro(depo, yil, ay, pazar)
    g = _gider_toplam(depo, yil, ay, pazar)
    if c is None or g is None:
        return None
    return c - g

def _ekstra(depo, yil, ay, kalem):
    try:
        return float(depo[str(yil)][str(ay)]["ekstra_gider"].get(kalem, 0) or 0)
    except:
        return None

def _detay(depo, yil, ay, alan):
    try:
        toplam = 0.0
        for p in PAZARYERLERI:
            toplam += float(depo[str(yil)][str(ay)]["pazaryeri"].get(p, {}).get(alan, 0) or 0)
        return toplam
    except:
        return None

def _sifir_ise_none(val):
    """0 değerini None olarak yaz ki Excel hücreleri boş görünsün."""
    if val is None or val == 0.0:
        return None
    return val


# ─── Ana yazma fonksiyonu ────────────────────────────────────────────────────

def rapor_yaz(sonuclar=None):
    """
    Mevcut RAPOR_EXCEL dosyasını açar, sadece veri hücrelerini günceller.
    Formüller, stiller ve diğer her şey korunur.
    """
    depo = depo_yukle()

    try:
        wb = load_workbook(RAPOR_EXCEL)
    except FileNotFoundError:
        print(f"[HATA] '{RAPOR_EXCEL}' bulunamadı!")
        print("  config.py içinde RAPOR_EXCEL yolunu kontrol et.")
        print("  Örnek: RAPOR_EXCEL = r'C:\\Kullanıcılar\\sen\\Desktop\\2026_Kar_Raporu.xlsx'")
        return

    ws_ciro    = wb["Ciro"]
    ws_gider   = wb["Giderler"]
    ws_kar     = wb["Kar"]

    yil = str(RAPOR_YILI)

    yazilan = 0

    for ay_no in range(1, 13):
        ay_str = str(ay_no)
        col    = _ay_col(ay_no)

        # Sadece depoda verisi olan ayları yaz
        if yil not in depo or ay_str not in depo[yil]:
            continue

        # ── CİRO SAYFASI ──────────────────────────────────────────────────
        for pazar, satir in PAZAR_SATIRLARI.items():
            val = _sifir_ise_none(_ciro(depo, RAPOR_YILI, ay_no, pazar))
            ws_ciro.cell(row=satir, column=col).value = val

        # ── GİDERLER SAYFASI – Pazaryeri toplam giderleri ─────────────────
        for pazar, satir in PAZAR_SATIRLARI.items():
            val = _sifir_ise_none(_gider_toplam(depo, RAPOR_YILI, ay_no, pazar))
            ws_gider.cell(row=satir, column=col).value = val

        # ── GİDERLER SAYFASI – Ekstra giderler ────────────────────────────
        for kalem, satir in EKSTRA_SATIRLARI.items():
            val = _sifir_ise_none(_ekstra(depo, RAPOR_YILI, ay_no, kalem))
            ws_gider.cell(row=satir, column=col).value = val

        # ── GİDERLER SAYFASI – Gider kalemi detay tablosu ─────────────────
        for alan, satir in DETAY_SATIRLARI.items():
            val = _sifir_ise_none(_detay(depo, RAPOR_YILI, ay_no, alan))
            ws_gider.cell(row=satir, column=col).value = val

        # ── KAR SAYFASI ───────────────────────────────────────────────────
        for pazar, satir in PAZAR_SATIRLARI.items():
            val = _sifir_ise_none(_kar(depo, RAPOR_YILI, ay_no, pazar))
            ws_kar.cell(row=satir, column=col).value = val

        yazilan += 1

    wb.save(RAPOR_EXCEL)
    print(f"[✓] {yazilan} ay verisi '{RAPOR_EXCEL}' dosyasına yazıldı.")
    if yazilan == 0:
        print("  [!] Hiç veri yazılmadı — ay_verileri.json dolu mu kontrol et.")