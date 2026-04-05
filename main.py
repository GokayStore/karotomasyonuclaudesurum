"""
main.py - Çalıştır: python main.py veya Kar_Otomasyonunu_Baslat.bat
Sürekli çalışır, 5 dakikada bir yeni sipariş kontrol eder.
Ay sonunda otomatik olarak tüm kırılımlı raporu Excel'e yazar ve ekranda gösterir.
"""
import time
import os
import csv
import datetime
import json
from sentos_api import get_orders
from excel_reader import maliyet_yukle
from calculator import hesapla
from veri_deposu import ay_verisi_guncelle, depo_yukle, PAZARYERLERI
from config import MALIYET_EXCEL, RAPOR_EXCEL
from report_writer import rapor_yaz

CANLI_AKIS_CSV  = "canli_akis.csv"
DURUM_DOSYASI   = "bot_durum.json"   # Hangi ayda olduğumuzu hatırlamak için

# ─── Durum yönetimi ──────────────────────────────────────────────────────────

def durum_yukle():
    if os.path.exists(DURUM_DOSYASI):
        with open(DURUM_DOSYASI, "r", encoding="utf-8") as f:
            return json.load(f)
    bugun = datetime.date.today()
    return {"aktif_ay": bugun.month, "aktif_yil": bugun.year, "ay_sonu_yapildi": False}

def durum_kaydet(d):
    with open(DURUM_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

# ─── CSV işlemleri ───────────────────────────────────────────────────────────

def gecmis_siparisleri_yukle():
    islenenler = set()
    if os.path.exists(CANLI_AKIS_CSV):
        with open(CANLI_AKIS_CSV, mode="r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if "siparis_no" in row:
                    islenenler.add(row["siparis_no"])
    return islenenler

def canli_akis_kaydet(sonuc):
    dosya_var_mi = os.path.exists(CANLI_AKIS_CSV)
    with open(CANLI_AKIS_CSV, mode="a", newline="", encoding="utf-8-sig") as f:
        alanlar = ["siparis_no","tarih","pazaryeri","sku","urun_adi","adet",
                   "satis_fiyati","alis_maliyeti","kargo_gider","komisyon_gider",
                   "diger_gider","sabit_gider","net_kar","kar_marji"]
        writer = csv.DictWriter(f, fieldnames=alanlar, extrasaction="ignore")
        if not dosya_var_mi:
            writer.writeheader()
        writer.writerow(sonuc)

# ─── Ay sonu raporu ──────────────────────────────────────────────────────────

AYLAR_TR = ["","Ocak","Şubat","Mart","Nisan","Mayıs","Haziran",
            "Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"]

def ay_sonu_raporu(ay, yil):
    """
    Ay bitti → Excel'e tam kırılımı yazar + terminalde net özet gösterir.
    """
    depo = depo_yukle()
    ay_str  = str(ay)
    yil_str = str(yil)

    if yil_str not in depo or ay_str not in depo[yil_str]:
        print(f"[!] {AYLAR_TR[ay]} {yil} için veri deposunda kayıt yok.")
        return

    veri = depo[yil_str][ay_str]

    # Excel'e yaz
    rapor_yaz()

    # ── Terminal özeti ────────────────────────────────────────────────────
    W  = 62
    print()
    print("█" * W)
    print(f"  🏆  {AYLAR_TR[ay].upper()} {yil}  —  AY SONU KÂR RAPORU")
    print("█" * W)

    toplam_ciro  = 0.0
    toplam_alis  = 0.0
    toplam_kargo = 0.0
    toplam_kom   = 0.0
    toplam_diger = 0.0
    toplam_sabit = 0.0
    toplam_kar   = 0.0

    print(f"\n{'Pazaryeri':<14} {'Ciro':>10} {'Alış':>10} {'Kargo':>8} {'Komisyon':>10} {'Diğer':>8} {'Net Kâr':>10}")
    print("─" * W)

    for pazar in PAZARYERLERI:
        p = veri["pazaryeri"].get(pazar, {})
        ciro  = float(p.get("ciro",     0) or 0)
        alis  = float(p.get("alis",     0) or 0)
        kargo = float(p.get("kargo",    0) or 0)
        kom   = float(p.get("komisyon", 0) or 0)
        diger = float(p.get("diger",    0) or 0)
        sabit = float(p.get("sabit",    0) or 0)
        kar   = ciro - alis - kargo - kom - diger - sabit

        if ciro == 0 and kar == 0:
            continue  # boş pazaryerini gösterme

        toplam_ciro  += ciro
        toplam_alis  += alis
        toplam_kargo += kargo
        toplam_kom   += kom
        toplam_diger += diger
        toplam_sabit += sabit
        toplam_kar   += kar

        kar_str = f"{kar:>10,.0f}₺"
        if kar < 0:
            kar_str = f"({abs(kar):>9,.0f}₺)"

        print(f"{pazar:<14} {ciro:>9,.0f}₺ {alis:>9,.0f}₺ {kargo:>7,.0f}₺ {kom:>9,.0f}₺ {diger:>7,.0f}₺ {kar_str}")

    print("─" * W)

    # Ekstra giderler
    ekstra_toplam = 0.0
    ekstra_satirlari = []
    for kalem, val in veri.get("ekstra_gider", {}).items():
        v = float(val or 0)
        if v > 0:
            ekstra_toplam += v
            ekstra_satirlari.append((kalem, v))

    print(f"\n{'PLATFORM GİDERLERİ':<14} {'':>10} {toplam_alis:>9,.0f}₺ {toplam_kargo:>7,.0f}₺ {toplam_kom:>9,.0f}₺ {toplam_diger:>7,.0f}₺")

    if ekstra_satirlari:
        print(f"\n  Diğer Giderler:")
        for kalem, val in ekstra_satirlari:
            print(f"    • {kalem:<22} {val:>10,.0f} ₺")
        print(f"    {'TOPLAM DİĞER GİDER':<22} {ekstra_toplam:>10,.0f} ₺")

    net_kar_gercek = toplam_kar - ekstra_toplam
    toplam_gider   = (toplam_alis + toplam_kargo + toplam_kom +
                      toplam_diger + toplam_sabit + ekstra_toplam)
    kar_marji      = (net_kar_gercek / toplam_ciro * 100) if toplam_ciro else 0

    print()
    print("═" * W)
    print(f"  💰 TOPLAM CİRO      : {toplam_ciro:>14,.2f} ₺")
    print(f"  📦 TOPLAM GİDER     : {toplam_gider:>14,.2f} ₺")
    print(f"     ↳ Alış Gideri    : {toplam_alis:>14,.2f} ₺")
    print(f"     ↳ Kargo          : {toplam_kargo:>14,.2f} ₺")
    print(f"     ↳ Komisyon       : {toplam_kom:>14,.2f} ₺")
    print(f"     ↳ Diğer/Sabit    : {toplam_diger + toplam_sabit:>14,.2f} ₺")
    if ekstra_toplam:
        print(f"     ↳ Bağkur/Vergi vs: {ekstra_toplam:>14,.2f} ₺")
    print("─" * W)

    if net_kar_gercek >= 0:
        print(f"  ✅ NET KÂR          : {net_kar_gercek:>14,.2f} ₺  (%{kar_marji:.1f})")
    else:
        print(f"  ❌ NET ZARAR        : {net_kar_gercek:>14,.2f} ₺  (%{kar_marji:.1f})")

    print("═" * W)
    print(f"  Rapor → {RAPOR_EXCEL}")
    print("█" * W)
    print()

# ─── Ana döngü ───────────────────────────────────────────────────────────────

def main():
    durum = durum_yukle()
    print("=" * 55)
    print(f"  DİNAMİK KÂR OTOMASYONU BAŞLADI")
    print(f"  Aktif dönem: {AYLAR_TR[durum['aktif_ay']]} {durum['aktif_yil']}")
    print("=" * 55)

    islenen_siparisler = gecmis_siparisleri_yukle()
    if islenen_siparisler:
        print(f"[*] {len(islenen_siparisler)} işlenmiş sipariş hafızada.")
    else:
        print("[*] Yeni dönem — geçmiş sipariş yok.")

    son_maliyet_guncelleme = 0
    maliyetler = {}

    while True:
        try:
            bugun     = datetime.date.today()
            aktif_ay  = durum["aktif_ay"]
            aktif_yil = durum["aktif_yil"]

            # ── AY SONU KONTROLÜ ──────────────────────────────────────────
            # Eğer sistem yeni bir aya geçtiyse → önceki ayın raporunu yap
            if (bugun.month != aktif_ay or bugun.year != aktif_yil):
                if not durum.get("ay_sonu_yapildi", False):
                    print(f"\n{'='*55}")
                    print(f"  📅 AY SONU! {AYLAR_TR[aktif_ay]} {aktif_yil} kapanıyor...")
                    print(f"{'='*55}")
                    ay_sonu_raporu(aktif_ay, aktif_yil)

                    # Yeni aya geç
                    durum["aktif_ay"]       = bugun.month
                    durum["aktif_yil"]      = bugun.year
                    durum["ay_sonu_yapildi"] = False
                    durum_kaydet(durum)

                    # Yeni ay için CSV'yi sıfırla (çift kayıt seti de sıfırla)
                    if os.path.exists(CANLI_AKIS_CSV):
                        os.rename(CANLI_AKIS_CSV,
                                  f"canli_akis_{aktif_yil}_{aktif_ay:02d}.csv")
                    islenen_siparisler = set()
                    print(f"[*] {AYLAR_TR[bugun.month]} {bugun.year} dönemi başladı.")
                    continue

            # ── MALİYET DOSYASI DEĞİŞTİ Mİ? ──────────────────────────────
            try:
                mevcut = os.path.getmtime(MALIYET_EXCEL)
                if mevcut > son_maliyet_guncelleme:
                    print(f"\n[!] Maliyet dosyası güncellendi, yeniden okunuyor...")
                    maliyetler = maliyet_yukle()
                    son_maliyet_guncelleme = mevcut
            except FileNotFoundError:
                print(f"[HATA] '{MALIYET_EXCEL}' bulunamadı!")
                time.sleep(60)
                continue

            if not maliyetler:
                print("[HATA] Maliyet verisi boş.")
                time.sleep(60)
                continue

            # ── YENİ SİPARİŞ KONTROLÜ ─────────────────────────────────────
            print(f"[{time.strftime('%H:%M:%S')}] Sipariş kontrolü...", end=" ", flush=True)
            tum_siparisler  = get_orders(ay=aktif_ay, yil=aktif_yil)
            yeni_siparisler = [s for s in tum_siparisler
                               if s["siparis_no"] not in islenen_siparisler]

            if not yeni_siparisler:
                print("Yeni sipariş yok.")
            else:
                print(f"{len(yeni_siparisler)} YENİ SİPARİŞ!")
                hesaplananlar = []
                for siparis in yeni_siparisler:
                    sonuc = hesapla(siparis, maliyetler)
                    hesaplananlar.append(sonuc)
                    if not sonuc["hata"]:
                        canli_akis_kaydet(sonuc)
                        print(f"  ✓ {sonuc['tarih']} | {sonuc['pazaryeri']:<14} | "
                              f"{sonuc['urun_adi'][:22]:<22} | Kâr: {sonuc['net_kar']:>8,.2f} ₺")
                    else:
                        print(f"  ✗ {sonuc['siparis_no']} — {sonuc['hata']}")
                    islenen_siparisler.add(siparis["siparis_no"])

                ay_verisi_guncelle(aktif_ay, aktif_yil, hesaplananlar)
                print(f"  → {len([h for h in hesaplananlar if not h['hata']])} sipariş JSON'a kaydedildi. (Excel ay sonunda güncellenecek)")

        except Exception as e:
            print(f"\n[HATA] {e}")
            import traceback; traceback.print_exc()

        time.sleep(300)   # 5 dakika bekle

if __name__ == "__main__":
    main()