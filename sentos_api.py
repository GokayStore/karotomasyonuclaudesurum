import requests
from config import SENTOS_API_URL, SENTOS_API_KEY, SENTOS_PASSWORD, RAPOR_AYI, RAPOR_YILI
import datetime

def get_orders(ay=RAPOR_AYI, yil=RAPOR_YILI):
    """
    Sentos'tan o aya ait siparişleri çeker.
    """
    # Dönem hesapla
    baslangic = datetime.date(yil, ay, 1).isoformat()
    if ay == 12:
        bitis = datetime.date(yil + 1, 1, 1).isoformat()
    else:
        bitis = datetime.date(yil, ay + 1, 1).isoformat()

    print(f"[*] Gerçek API bağlantısı kuruluyor... {baslangic} - {bitis}")

    try:
        # Şifreyle (Basic Auth) bağlanmayı deniyoruz
        response = requests.get(
            f"{SENTOS_API_URL}/orders",
            auth=(SENTOS_API_KEY, SENTOS_PASSWORD),  # <--- ŞİFREYİ BURAYA EKLEDİK
            headers={"Content-Type": "application/json"},
            params={"start_date": baslangic, "end_date": bitis, "status": "delivered"},
        )
        response.raise_for_status()
        raw = response.json()          # API'nin döndürdüğü ham veri
        
        # Gelen veriyi bizim sistemin anlayacağı formata çevir
        return _parse_orders(raw)      

    except requests.exceptions.RequestException as e:
        print(f"[HATA] Sentos API'ye bağlanırken sorun oluştu: {e}")
        return []

def _parse_orders(raw):
    """
    Ham API verisini standart formata çevirir.
    raw = API'den gelen JSON (liste veya dict olabilir)
    """
    siparisler = []
    # API'den gelen yanıta göre "orders" kısmı değişebilir
    for item in raw.get("orders", raw):           
        siparisler.append({
            "siparis_no":  item.get("orderNumber", ""),
            "pazaryeri":   item.get("marketplace", ""),
            "sku":         item.get("sku", item.get("stockCode", "")),
            "adet":        int(item.get("quantity", 1)),
            "satis_fiyati": float(item.get("salePrice", 0)),
            "tarih":       item.get("orderDate", "")[:10],
        })
    return siparisler