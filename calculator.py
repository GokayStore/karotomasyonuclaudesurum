"""
calculator.py
Her sipariş için kar hesaplar.
"""

from config import PAZARYERI_MAP


def hesapla(siparis, maliyetler):
    """
    Tek bir sipariş için kar hesaplar.

    Formül:
    Net Kar = (Satış Fiyatı × Adet)
            - (Alış Fiyatı × Adet)
            - (Sabit Gider × Adet)
            - (Kargo × Adet)
            - (Komisyon × Adet)          # komisyon tutar olarak okunur
            - (Diğer Giderler × Adet)
    """
    sku       = siparis["sku"]
    pazar_api = siparis["pazaryeri"]          # API'den gelen pazaryeri adı
    adet      = siparis["adet"]
    satis     = siparis["satis_fiyati"]

    # Pazaryeri eşleştir (API adı → Excel adı)
    pazar_excel = PAZARYERI_MAP.get(pazar_api, pazar_api)

    # Ürün maliyetlerini bul
    urun = maliyetler.get(sku)
    if not urun:
        return _bos_satir(siparis, hata=f"SKU bulunamadı: {sku}")

    pm = urun["pazaryeri"].get(pazar_excel)
    if not pm:
        return _bos_satir(siparis, hata=f"Pazaryeri bulunamadı: {pazar_excel}")

    alis    = urun["alis_fiyati"]
    sabit   = urun["sabit_gider"]
    kargo   = pm["kargo"]
    komisyon= pm["komisyon"]
    diger   = pm["diger"]

    toplam_satis    = satis * adet
    toplam_alis     = alis  * adet
    toplam_sabit    = sabit * adet
    toplam_kargo    = kargo * adet
    toplam_komisyon = komisyon * adet
    toplam_diger    = diger * adet
    toplam_gider    = toplam_alis + toplam_sabit + toplam_kargo + toplam_komisyon + toplam_diger
    net_kar         = toplam_satis - toplam_gider
    kar_marji       = (net_kar / toplam_satis * 100) if toplam_satis else 0

    return {
        "siparis_no":        siparis["siparis_no"],
        "tarih":             siparis["tarih"],
        "pazaryeri":         pazar_excel,
        "sku":               sku,
        "urun_adi":          urun["urun_adi"],
        "adet":              adet,
        "satis_fiyati":      satis,
        "toplam_satis":      toplam_satis,
        "alis_maliyeti":     toplam_alis,
        "sabit_gider":       toplam_sabit,
        "kargo_gider":       toplam_kargo,
        "komisyon_gider":    toplam_komisyon,
        "diger_gider":       toplam_diger,
        "toplam_gider":      toplam_gider,
        "net_kar":           net_kar,
        "kar_marji":         kar_marji,
        "hata":              "",
    }


def toplu_hesapla(siparisler, maliyetler):
    sonuclar = []
    hatalar  = []
    for s in siparisler:
        r = hesapla(s, maliyetler)
        sonuclar.append(r)
        if r["hata"]:
            hatalar.append(r["hata"])

    if hatalar:
        print(f"[!] {len(hatalar)} sipariş eşleştirilemedi:")
        for h in hatalar:
            print(f"    - {h}")

    print(f"[✓] {len(sonuclar) - len(hatalar)} sipariş hesaplandı.")
    return sonuclar


def _bos_satir(siparis, hata=""):
    return {
        "siparis_no":     siparis["siparis_no"],
        "tarih":          siparis["tarih"],
        "pazaryeri":      siparis["pazaryeri"],
        "sku":            siparis["sku"],
        "urun_adi":       "",
        "adet":           siparis["adet"],
        "satis_fiyati":   siparis["satis_fiyati"],
        "toplam_satis":   siparis["satis_fiyati"] * siparis["adet"],
        "alis_maliyeti":  0, "sabit_gider": 0, "kargo_gider": 0,
        "komisyon_gider": 0, "diger_gider": 0, "toplam_gider": 0,
        "net_kar":        0, "kar_marji":   0,
        "hata":           hata,
    }