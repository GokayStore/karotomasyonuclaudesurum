"""
excel_reader.py
Maliyet Excel dosyanı okur ve SKU bazlı maliyet sözlüğü döndürür.
"""

import pandas as pd
from config import MALIYET_EXCEL, PAZARYERI_MAP


# Excel'deki pazaryeri bloklarının sütun yapısı (her blok aynı sırada)
BLOK_SUTUNLAR = [
    "kargo",        # Kargo ve Hizmet Bedeli
    "diger",        # Diğer Giderler
    "komisyon",     # Komisyon
    "kar_orani",    # İstenen Kâr Oranı
    "hesap",        # Hesap (formül sütunu)
    "min_fiyat",    # Maliyetsiz En Düşük Tutar
    "buybox",       # Buybox fiyatı
    "kar10",        # %10 Kâr
    "x025",         # [X] x %0,25
    "_bitis",       # Pazaryeri adı (boşluk/ayraç sütun)
]


def maliyet_yukle():
    """
    Excel'i okur, her SKU için tüm maliyetleri döndürür.
    Dönen yapı:
    {
        "SKU-001": {
            "urun_adi":    "...",
            "alis_fiyati": 120.0,
            "sabit_gider": 15.0,
            "toplam_gider":135.0,
            "pazaryeri": {
                "Trendyol": {"kargo": 14.9, "diger": 0, "komisyon": 45.2, ...},
                "Hepsiburada": {...},
                ...
            }
        },
        ...
    }
    """
    try:
        df = pd.read_excel(MALIYET_EXCEL, header=0, dtype=str)
    except FileNotFoundError:
        print(f"[HATA] '{MALIYET_EXCEL}' bulunamadı! Dosya adını config.py'den kontrol et.")
        return {}

    df.columns = [str(c).strip() for c in df.columns]

    # Sütun indekslerini tespit et
    cols = list(df.columns)

    maliyetler = {}
    for _, row in df.iterrows():
        sku = str(row.iloc[0]).strip()
        if not sku or sku in ("nan", "Stok Kodu"):
            continue

        def num(idx):
            try:
                v = row.iloc[idx]
                if pd.isna(v) or str(v).strip() in ("", "nan"):
                    return 0.0
                return float(str(v).replace(",", ".").replace("₺", "").strip())
            except:
                return 0.0

        kayit = {
            "urun_adi":    str(row.iloc[1]).strip(),
            "tedarikci":   str(row.iloc[2]).strip(),
            "alis_fiyati": num(4),   # Alış Fiyatı (5. sütun, 0-indexed=4)
            "sabit_gider": num(5),   # Sabit Gider
            "toplam_gider":num(6),   # Toplam Gider
            "pazaryeri":   {}
        }

        # Her pazaryeri bloğu 10 sütun kaplar, 7. sütundan başlar
        # Trendyol=7, Hepsiburada=17, Amazon=27, n11=37, Pazarama=47, İdefix=57
        # Excel adlarını (values) anahtar olarak kullan, calculator ile tutarlı olsun
        pazaryerleri = list(PAZARYERI_MAP.items())
        for i, (pazar_api, pazar_excel) in enumerate(pazaryerleri):
            offset = 7 + (i * 10)
            kayit["pazaryeri"][pazar_excel] = {
                "kargo":     num(offset),
                "diger":     num(offset + 1),
                "komisyon":  num(offset + 2),
                "kar_orani": num(offset + 3),
                "min_fiyat": num(offset + 5),
                "buybox":    num(offset + 6),
            }

        maliyetler[sku] = kayit

    print(f"[✓] {len(maliyetler)} ürün maliyeti yüklendi.")
    return maliyetler