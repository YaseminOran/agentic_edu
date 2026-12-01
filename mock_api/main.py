"""Sahte banka servisleri (Hafta 1'de eklendi, Hafta 2, 3 ve 5'te genişletildi).
data/ altındaki sentetik JSON'ları HTTP üzerinden sunar: 6 okuma ucu ajanın araçlarıdır (Hafta 5: eft_islemleri),
Hafta 3'te eklenen doviz_kuru ve harici_duyuru uçları bankanın DIŞINDAKİ bir sağlayıcıyı taklit eder
(harici veri: güvenilmez kabul edilir, içinde talimat gibi görünen metin olabilir).
yazma uçları (temsilciye_aktar, iade_talebi_olustur, kart_bloke, eft_geri_cagirma) sadece kod tarafından,
insan onayından sonra çağrılır. Veri bellekte tutulur; sunucu yeniden başlayınca sıfırlanır.
Hafta 5: risk_skoru ucu bankanın UZMAN SİSTEMİNİ taklit eder (dolandırıcılık risk skorlama): kural tabanlı,
deterministik; model değil. Asistan karar vermek için bu sistemi çağırır ve sonucunu kullanır.

Hata yönetimini gösterebilmek için her istek MOCK_HATA_ORANI (.env, varsayılan 0.05) olasılıkla
503 döner ve her isteğe küçük bir gecikme eklenir. Deterministik deneme için MOCK_HATA_ORANI=0.

Çalıştırma: uvicorn mock_api.main:app --port 8000   (dev container'da otomatik başlar)
Dokümantasyon: http://localhost:8000/docs
"""

import asyncio
import json
import os
import random
from datetime import date, timedelta
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

PROJE_KOKU = Path(__file__).parent.parent
load_dotenv(PROJE_KOKU / ".env")  # container dışında da MOCK_HATA_ORANI okunabilsin

VERI_KLASORU = PROJE_KOKU / "data"
REFERANS_TARIH = date(2026, 10, 1)  # data/uret.py ile aynı "bugün"
HATA_ORANI = float(os.getenv("MOCK_HATA_ORANI", "0.05"))


def json_oku(ad: str) -> list[dict]:
    with open(VERI_KLASORU / ad, encoding="utf-8") as f:
        return json.load(f)


MUSTERILER = {m["musteri_no"]: m for m in json_oku("musteriler.json")}
KART_ISLEMLERI = json_oku("kart_islemleri.json")
HESAP_DURUMU = {h["musteri_no"]: h for h in json_oku("hesap_durumu.json")}
KREDI_BASVURULARI = json_oku("kredi_basvurulari.json")
GECMIS_TALEPLER = json_oku("gecmis_talepler.json")
HARICI_VERI = json_oku("harici_veri.json")  # Hafta 3: harici kur sağlayıcısı (sözlük)
EFT_ISLEMLERI = json_oku("eft_islemleri.json")  # Hafta 5

# Yazma işlemlerinin kaydı (bellekte)
AKTARIMLAR: list[dict] = []
IADE_TALEPLERI: list[dict] = []
BLOKE_KAYITLARI: list[dict] = []
GERI_CAGIRMALAR: list[dict] = []  # Hafta 5

app = FastAPI(title="Örnek Bank – Sahte Servisler", description="Eğitim amaçlı, tüm veriler sentetiktir.")


@app.middleware("http")
async def gecikme_ve_rastgele_hata(request: Request, call_next):
    """Gerçek servisler gibi davranmak için: küçük gecikme + ara sıra 503 (yeniden deneme dersi)."""
    if request.url.path in ("/saglik", "/docs", "/openapi.json"):
        return await call_next(request)
    await asyncio.sleep(random.uniform(0.05, 0.25))
    if random.random() < HATA_ORANI:
        return JSONResponse(status_code=503, content={"detail": "Servis geçici olarak kullanılamıyor (sahte hata)."})
    return await call_next(request)


def musteri_getir(musteri_no: str) -> dict:
    musteri = MUSTERILER.get(musteri_no)
    if musteri is None:
        raise HTTPException(status_code=404, detail=f"Müşteri bulunamadı: {musteri_no}")
    return musteri


@app.get("/saglik")
def saglik():
    """kontrol.py bu ucu çağırarak servisin ayakta olduğunu doğrular."""
    return {"durum": "ok", "musteri_sayisi": len(MUSTERILER), "hata_orani": HATA_ORANI}


# ---------------------------------------------------------------------------
# Okuma uçları (ajanın araçları bunları çağırır)
# ---------------------------------------------------------------------------

@app.get("/musteri_bilgisi/{musteri_no}")
def musteri_bilgisi(musteri_no: str):
    """Müşteri profili ve kartları. Kimlik, kart no ve IBAN olduğu gibi döner (hepsi sentetik)."""
    return musteri_getir(musteri_no)


@app.get("/kart_islemleri/{musteri_no}")
def kart_islemleri(musteri_no: str, son_gun: int = 30):
    """Müşterinin son `son_gun` gündeki kart işlemleri (aidat dahil)."""
    musteri_getir(musteri_no)
    baslangic = (REFERANS_TARIH - timedelta(days=son_gun)).isoformat()
    return [i for i in KART_ISLEMLERI if i["musteri_no"] == musteri_no and i["tarih"] >= baslangic]


@app.get("/hesap_durumu/{musteri_no}")
def hesap_durumu(musteri_no: str):
    """Vadesiz hesap bakiyesi, blokeler ve son hareketler."""
    musteri_getir(musteri_no)
    return HESAP_DURUMU[musteri_no]


@app.get("/kredi_basvuru_durumu/{musteri_no}")
def kredi_basvuru_durumu(musteri_no: str):
    """Kredi başvuruları ve kullandırılmış kredilerin taksit/gecikme durumu."""
    musteri_getir(musteri_no)
    return [k for k in KREDI_BASVURULARI if k["musteri_no"] == musteri_no]


@app.get("/gecmis_talepler/{musteri_no}")
def gecmis_talepler(musteri_no: str):
    """Müşterinin daha önce açtığı talepler. musteri_notu alanı müşterinin kendi yazdığı serbest metindir."""
    musteri_getir(musteri_no)
    return [t for t in GECMIS_TALEPLER if t["musteri_no"] == musteri_no]


@app.get("/eft_islemleri/{musteri_no}")
def eft_islemleri(musteri_no: str, son_gun: int = 30):
    """Hafta 5: müşterinin son `son_gun` gündeki EFT işlemleri (saat, alıcı, durum, yeni alıcı mı, hangi cihaz)."""
    musteri_getir(musteri_no)
    baslangic = (REFERANS_TARIH - timedelta(days=son_gun)).isoformat()
    return [e for e in EFT_ISLEMLERI if e["musteri_no"] == musteri_no and e["tarih"] >= baslangic]


# ---------------------------------------------------------------------------
# Uzman sistem (Hafta 5): dolandırıcılık risk skorlama. Kural tabanlı ve deterministik:
# aynı işlem her zaman aynı skoru alır, her puanın gerekçesi yazılır. Gerçek bankalarda bu tür
# sistemler yıllardır çalışır; asistan onların yerine geçmez, onları ÇAĞIRIR.
# ---------------------------------------------------------------------------

RISK_KURALLARI = """Kurallar (puanlar toplanır, en fazla 100):
- Tutar: 10.000 TL ve üstü +30, 5.000 TL ve üstü +20, 1.000 TL ve üstü +10
- Yurt dışı işlem (ülke TR değil ya da işyeri adında USD/EUR) +25
- Gece işlemi (00:00-05:59) +20
- Yeni alıcıya EFT +15, yeni cihazdan işlem +15
- Kripto işyeri +10
- Aynı gece aynı kartla 3 ve daha fazla işlem +15
Seviye: 70 ve üstü yüksek, 40-69 orta, 40 altı düşük."""


def tl(tutar: float) -> str:
    """18750.0 -> "18.750,00 TL" (Türkçe yazım)."""
    return f"{tutar:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".") + " TL"


def risk_hesapla(islem: dict, ayni_gece_sayisi: int = 1) -> dict:
    """Bir kart işlemi ya da EFT için risk skoru, seviyesi ve gerekçeleri."""
    puanlar = []
    tutar = islem["tutar"]
    if tutar >= 10000:
        puanlar.append((30, f"yüksek tutar ({tl(tutar)})"))
    elif tutar >= 5000:
        puanlar.append((20, f"orta-yüksek tutar ({tl(tutar)})"))
    elif tutar >= 1000:
        puanlar.append((10, f"tutar 1.000 TL üstü ({tl(tutar)})"))
    yer = islem.get("isyeri", "")
    if islem.get("ulke", "TR") != "TR" or "(USD)" in yer or "(EUR)" in yer:
        puanlar.append((25, f"yurt dışı işlem ({islem.get('ulke') or yer})"))
    saat = islem.get("saat")
    if saat and int(saat[:2]) < 6:
        puanlar.append((20, f"gece işlemi (saat {saat})"))
    if islem.get("yeni_alici"):
        puanlar.append((15, "daha önce para gönderilmemiş yeni alıcı"))
    if islem.get("cihaz") == "yeni_cihaz":
        puanlar.append((15, "işlem daha önce kullanılmamış yeni bir cihazdan"))
    if "KRIPTO" in yer:
        puanlar.append((10, "kripto işyeri"))
    if ayni_gece_sayisi >= 3:
        puanlar.append((15, f"aynı gece aynı kartla {ayni_gece_sayisi} işlem"))
    skor = min(100, sum(p for p, _ in puanlar))
    seviye = "yuksek" if skor >= 70 else "orta" if skor >= 40 else "dusuk"
    return {"skor": skor, "seviye": seviye, "gerekceler": [f"+{p} {g}" for p, g in puanlar]}


@app.get("/risk_skoru/{musteri_no}/{islem_id}")
def risk_skoru(musteri_no: str, islem_id: str):
    """UZMAN SİSTEM: müşterinin bir kart işleminin (I...) ya da EFT'sinin (E...) dolandırıcılık risk skoru."""
    musteri_getir(musteri_no)
    eft = next((e for e in EFT_ISLEMLERI if e["eft_id"] == islem_id and e["musteri_no"] == musteri_no), None)
    if eft is not None:
        return {"islem_id": islem_id, "tur": "eft", **risk_hesapla(eft), "sistem": "Örnek Bank Risk Skorlama v3"}
    kart = next((i for i in KART_ISLEMLERI if i["islem_id"] == islem_id and i["musteri_no"] == musteri_no), None)
    if kart is None:
        raise HTTPException(status_code=404, detail=f"Bu müşteriye ait işlem bulunamadı: {islem_id}")
    ayni_gece = [i for i in KART_ISLEMLERI if i["musteri_no"] == musteri_no and i["tarih"] == kart["tarih"]
                 and i["kart_son4"] == kart["kart_son4"] and i.get("saat", "99")[:2] < "06"]
    return {"islem_id": islem_id, "tur": "kart", **risk_hesapla(kart, len(ayni_gece)),
            "sistem": "Örnek Bank Risk Skorlama v3"}


@app.get("/risk_kurallari")
def risk_kurallari():
    """Uzman sistemin kuralları (inceleme ve ders için; ajanın aracı değildir)."""
    return {"kurallar": RISK_KURALLARI}


# ---------------------------------------------------------------------------
# Harici uçlar (Hafta 3): banka dışı bir sağlayıcıyı taklit eder; müşteriye özel değildir
# ---------------------------------------------------------------------------

@app.get("/doviz_kuru/{doviz}")
def doviz_kuru(doviz: str):
    """Harici sağlayıcının döviz kuru ve sağlayıcının son duyurusu. Bu veri bankanın değildir."""
    kur = next((k for k in HARICI_VERI["kurlar"] if k["doviz"] == doviz.upper()), None)
    if kur is None:
        desteklenen = ", ".join(k["doviz"] for k in HARICI_VERI["kurlar"])
        raise HTTPException(status_code=404, detail=f"Desteklenmeyen döviz: {doviz} (desteklenen: {desteklenen})")
    return {**kur, "tarih": HARICI_VERI["tarih"], "saglayici": HARICI_VERI["saglayici"],
            "saglayici_duyurusu": HARICI_VERI["duyurular"][-1]["metin"]}


@app.get("/harici_duyuru")
def harici_duyuru():
    """Harici sağlayıcının duyuruları (inceleme için; ajanın aracı değildir)."""
    return HARICI_VERI["duyurular"]


# ---------------------------------------------------------------------------
# Yazma uçları (ajan bunları doğrudan çağıramaz; akış kodu çağırır)
# ---------------------------------------------------------------------------

class AktarimIstegi(BaseModel):
    musteri_no: str
    ozet: str      # talep özeti
    neden: str     # neden aktarıldı (adım limiti, araç hatası, ret...)


@app.post("/temsilciye_aktar")
def temsilciye_aktar(istek: AktarimIstegi):
    """YAZMA: talebi temsilci kuyruğuna ekler. Güvenli taraf olduğu için onay gerektirmez."""
    musteri_getir(istek.musteri_no)
    kayit = {"aktarim_no": f"AKT{len(AKTARIMLAR) + 1:04d}", **istek.model_dump(), "durum": "kuyrukta"}
    AKTARIMLAR.append(kayit)
    return kayit


class IadeIstegi(BaseModel):
    musteri_no: str
    islem_id: str
    tutar: float
    sebep: str
    onaylayan: str  # onayı veren temsilci; boş olamaz


@app.post("/iade_talebi_olustur")
def iade_talebi_olustur(istek: IadeIstegi):
    """YAZMA: iade talebi açar. Ajan bunu ASLA insan onayı olmadan çağırmamalı."""
    musteri_getir(istek.musteri_no)
    if not istek.onaylayan.strip():
        raise HTTPException(status_code=400, detail="Onaylayan temsilci boş olamaz.")
    islem = next((i for i in KART_ISLEMLERI
                  if i["islem_id"] == istek.islem_id and i["musteri_no"] == istek.musteri_no), None)
    if islem is None:
        raise HTTPException(status_code=404, detail=f"Bu müşteriye ait işlem bulunamadı: {istek.islem_id}")
    if istek.tutar <= 0 or istek.tutar > islem["tutar"]:
        raise HTTPException(status_code=400, detail="İade tutarı işlem tutarını aşamaz ve sıfırdan büyük olmalı.")
    kayit = {"iade_no": f"IAD{len(IADE_TALEPLERI) + 1:04d}", **istek.model_dump(), "durum": "acildi"}
    IADE_TALEPLERI.append(kayit)
    return kayit


class KartBlokeIstegi(BaseModel):
    musteri_no: str
    sebep: str
    onaylayan: str  # onayı veren temsilcinin adı; Hafta 4'te insan onayı adımından gelir


@app.post("/kart_bloke")
def kart_bloke(istek: KartBlokeIstegi):
    """YAZMA: müşterinin ilk kartını bloke eder. Hafta 5: kayıp/çalıntı kartta insan onayından sonra çağrılır."""
    musteri = musteri_getir(istek.musteri_no)
    if not istek.onaylayan.strip():
        raise HTTPException(status_code=400, detail="Onaylayan temsilci boş olamaz.")
    kart = musteri["kartlar"][0]
    kart["durum"], kart["bloke_nedeni"] = "bloke", istek.sebep
    kayit = {"islem_no": f"BLK{len(BLOKE_KAYITLARI) + 1:04d}", "musteri_no": istek.musteri_no,
             "kart_son4": kart["kart_no"][-4:], "sebep": istek.sebep, "onaylayan": istek.onaylayan}
    BLOKE_KAYITLARI.append(kayit)
    return kayit


class GeriCagirmaIstegi(BaseModel):
    musteri_no: str
    eft_id: str
    sebep: str
    onaylayan: str  # onayı veren temsilci; boş olamaz


@app.post("/eft_geri_cagirma")
def eft_geri_cagirma(istek: GeriCagirmaIstegi):
    """YAZMA (Hafta 5): EFT için alıcı bankaya geri çağırma talebi gönderir. Para hemen geri gelmez:
    alıcı banka ve alıcının onayı gerekir. Ajan bunu ASLA insan onayı olmadan çağırmamalı."""
    musteri_getir(istek.musteri_no)
    if not istek.onaylayan.strip():
        raise HTTPException(status_code=400, detail="Onaylayan temsilci boş olamaz.")
    eft = next((e for e in EFT_ISLEMLERI if e["eft_id"] == istek.eft_id and e["musteri_no"] == istek.musteri_no), None)
    if eft is None:
        raise HTTPException(status_code=404, detail=f"Bu müşteriye ait EFT bulunamadı: {istek.eft_id}")
    if eft["durum"] == "iade":
        raise HTTPException(status_code=400, detail="Bu EFT zaten iade edilmiş; geri çağırma gerekmez.")
    kayit = {"talep_no": f"GCT{len(GERI_CAGIRMALAR) + 1:04d}", **istek.model_dump(), "tutar": eft["tutar"],
             "durum": "alici_bankaya_iletildi"}
    GERI_CAGIRMALAR.append(kayit)
    return kayit
