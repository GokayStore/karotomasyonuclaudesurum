# =====================================================
#  SENTOS API BİLGİLERİ - BURAYA DOLDUR
# =====================================================
SENTOS_API_URL = "YAZILACAK"   # Sentos base URL
SENTOS_API_KEY = "YAZILACAK"       # API anahtarın
SENTOS_PASSWORD = "YAZILACAK"                         # Şifre (gerekiyorsa)

# =====================================================
#  DOSYA YOLLARI
# =====================================================
MALIYET_EXCEL = r"YAZILACAK"
RAPOR_EXCEL   = r"YAZILACAK"                # Raporun yazılacağı dosya

# =====================================================
#  PAZARYERİ AYARLARI
# =====================================================
# Sentos API'den gelen pazaryeri adları ile
# Excel sütun başlıklarını eşleştir
PAZARYERI_MAP = {
    "Trendyol":    "Trendyol",
    "Hepsiburada": "Hepsiburada",
    "Amazon":      "Amazon",
    "n11":         "n11",
    "Pazarama":    "Pazarama",
    "Idefix":      "İdefix",
}

# =====================================================
#  RAPOR DÖNEMİ (manuel ya da otomatik)
# =====================================================
import datetime
RAPOR_AYI  = datetime.date.today().month   # Otomatik bu ay
RAPOR_YILI = datetime.date.today().year    # Otomatik bu yıl