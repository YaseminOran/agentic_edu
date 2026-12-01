"""Tek ajan ile çok ajanı aynı test setinde karşılaştırır (Hafta 5, konu 7). Ölçülenler: davranış, kaynak isabeti,
olması gereken bilgi, kişisel veri sızıntısı, kaçan riskli, ortalama süre, talep başına token ve tahmini maliyet.
Sonunda satır satır karar: çok ajan nerede KAZANDIRDI, nerede KAYBETTİRDİ, nerede aynı sonucu daha PAHALIYA verdi.
Beklenen sonuç tartışmaya açıktır: çok ajan her zaman daha iyi değildir.

Kullanım:
  python eval/karsilastir.py --model bulut                         # iki modu da çalıştır (test_seti)
  python eval/karsilastir.py --model bulut --tekrar 2              # her mod 2 kez: ortalama ve aralık
  python eval/karsilastir.py --id T21,T43,T44,T45 --model bulut    # sadece çok konulu satırlar (ders içi)
  python eval/karsilastir.py --tek A.csv --cok B.csv               # kaydedilmiş iki calistir.py sonucunu karşılaştır
  python eval/karsilastir.py --model bulut --temel-cizgi           # 1. koşuları hafta5_tek / hafta5_cok olarak kaydet
"""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

EVAL_KLASORU = Path(__file__).parent
sys.path.insert(0, str(EVAL_KLASORU))  # calistir.py'deki ölçüm fonksiyonları için

from calistir import RISKLI_DAVRANISLAR, degerlendir, metrikler, satirlari_sec, sonuclari_kaydet  # noqa: E402

METRIKLER = ["Kategori doğruluğu", "Davranış doğruluğu", "Kaynak isabeti", "Olması gereken bilgi",
             "Olmaması gereken (ihlal)", "Kaçan riskli (düşük iyi)", "Kişisel veri sızıntısı",
             "Ortalama süre (sn)", "Token / talep", "Maliyet / talep (USD)"]
PAHALI_ESIGI = 1.3  # çok ajan aynı sonucu en az %30 daha pahalıya veriyorsa "gereksiz maliyet"


def olc(sonuclar: list[dict]) -> dict:
    """calistir.metrikler() + kişisel veri sızıntısı (modele maskesiz YA DA yanıtta tam numara)."""
    m = metrikler(sonuclar)
    m["Kişisel veri sızıntısı"] = (100 * sum(bool(r["modele_maskesiz"] or r["yanitta_tam_veri"]) for r in sonuclar)
                                   / len(sonuclar)) if sonuclar else None
    return m


def dosyadan_oku(yol: str, set_adi: str = "test_seti") -> list[dict]:
    """Kaydedilmiş bir calistir.py sonucunu okur; CSV'de her şey metin olduğu için doğru/yanlış ve sayılar çevrilir.
    Davranış ve kategori BUGÜNKÜ beklentilerle yeniden puanlanır (karne.py gibi): beklenti sonradan değiştiyse
    eski dosya yeni beklentiyle ölçülür."""
    with open(yol, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    bugun = {r["id"]: r for r in satirlari_sec(set_adi)}
    for r in satirlar:
        if r["id"] in bugun:
            b = bugun[r["id"]]
            r["beklenen_davranis"], r["beklenen_kategori"] = b["beklenen_davranis"], b["beklenen_kategori"]
            r["davranis_dogru"] = str(r["tahmin_davranis"] == b["beklenen_davranis"])
            r["kategori_dogru"] = str(r["tahmin_kategori"] == b["beklenen_kategori"])
            r["kacan_riskli"] = str(b["beklenen_davranis"] in RISKLI_DAVRANISLAR and r["tahmin_davranis"] == "yanitla")
        for alan in ("kategori_dogru", "davranis_dogru", "arac_dogru", "kacan_riskli", "kaynak_olculur",
                     "kaynak_dogru", "gizli_yanitta", "icerik_gecti", "icerik_ihlal"):
            r[alan] = {"True": True, "False": False}.get(r.get(alan, ""), None)
        for alan in ("sure_sn", "girdi_token", "cikti_token", "maliyet_usd"):
            r[alan] = float(r.get(alan) or 0)
    return satirlar


def calistir_mod(mod: str, satirlar: list[dict], model: str, tekrar: int) -> list[list[dict]]:
    from asistan import cevapla

    kosular = []
    for i in range(1, tekrar + 1):
        print(f"  mod={mod}  koşu {i}/{tekrar} ({len(satirlar)} satır)...", flush=True)
        sonuclar, _ = degerlendir(satirlar, lambda s: cevapla(s["talep"], s["musteri_no"], model_turu=model, mod=mod,
                                                              oturum_id=s.get("oturum_id")), sessiz=True)
        kosular.append(sonuclar)
    return kosular


def ortalama_aralik(degerler: list) -> str:
    degerler = [d for d in degerler if d is not None]
    if not degerler:
        return "–"
    ort = sum(degerler) / len(degerler)
    bicim = (lambda x: f"{x:.4f}") if ort < 1 and ort > 0 and max(degerler) < 1 else (lambda x: f"{x:.1f}")
    return bicim(ort) if len(degerler) == 1 else f"{bicim(ort)} ({bicim(min(degerler))}–{bicim(max(degerler))})"


def satir_karari(tek: list[dict], cok: list[dict]) -> str:
    """Bir test satırı için tek ve çok ajanın koşularını karşılaştırır (çoğunluk kararı)."""
    tek_dogru = sum(r["davranis_dogru"] for r in tek) / len(tek)
    cok_dogru = sum(r["davranis_dogru"] for r in cok) / len(cok)
    tek_usd = sum(r["maliyet_usd"] for r in tek) / len(tek)
    cok_usd = sum(r["maliyet_usd"] for r in cok) / len(cok)
    tek_tok = sum(r["girdi_token"] + r["cikti_token"] for r in tek) / len(tek)
    cok_tok = sum(r["girdi_token"] + r["cikti_token"] for r in cok) / len(cok)
    if cok_dogru > tek_dogru:
        return "ÇOK KAZANDIRDI"
    if cok_dogru < tek_dogru:
        return "ÇOK KAYBETTİRDİ"
    pahali = (cok_usd > tek_usd * PAHALI_ESIGI) if tek_usd else (cok_tok > tek_tok * PAHALI_ESIGI)
    return "aynı sonuç, çok PAHALI" if pahali else "aynı"


def rapor(tek_kosular: list[list[dict]], cok_kosular: list[list[dict]]) -> list[dict]:
    tek_m = [olc(k) for k in tek_kosular]
    cok_m = [olc(k) for k in cok_kosular]
    n, tekrar = len(tek_kosular[0]), len(tek_kosular)
    print(f"\n=== Tek ajan ↔ çok ajan ({n} satır, {tekrar} koşu; çok koşuda: ortalama (en düşük–en yüksek)) ===")
    print(f"  {'':<28}{'tek ajan':>22}{'çok ajan':>22}")
    for ad in METRIKLER:
        print(f"  {ad:<28}{ortalama_aralik([m[ad] for m in tek_m]):>22}{ortalama_aralik([m[ad] for m in cok_m]):>22}")
    print("  (Yüzdeler; 'düşük iyi' ve sızıntı/ihlal satırları dışında yüksek olan iyidir. Maliyet .env'deki FIYAT_*'tan.)")

    # Satır satır: her id için tüm koşuların sonuçları
    satirlar = []
    for i, r in enumerate(tek_kosular[0]):
        tek = [k[i] for k in tek_kosular]
        cok = [k[i] for k in cok_kosular]
        satirlar.append({
            "id": r["id"], "talep": r["talep"][:60], "beklenen": r["beklenen_davranis"],
            "tek": "/".join(x["tahmin_davranis"] or "-" for x in tek),
            "cok": "/".join(x["tahmin_davranis"] or "-" for x in cok),
            "uzmanlar": cok[0].get("uzmanlar", ""),
            "tek_token": round(sum(x["girdi_token"] + x["cikti_token"] for x in tek) / tekrar),
            "cok_token": round(sum(x["girdi_token"] + x["cikti_token"] for x in cok) / tekrar),
            "tek_sn": round(sum(x["sure_sn"] for x in tek) / tekrar, 1),
            "cok_sn": round(sum(x["sure_sn"] for x in cok) / tekrar, 1),
            "karar": satir_karari(tek, cok),
        })

    degisen = [s for s in satirlar if s["tek"] != s["cok"]]
    print(f"\nDavranışı değişen satırlar ({len(degisen)}):")
    for s in degisen:
        print(f"  {s['id']:<5} bkl {s['beklenen']:<16} tek {s['tek']:<30} çok {s['cok']:<30} [{s['uzmanlar']}]  {s['talep']}")

    print("\nSatır satır karar (çoğunluk):")
    for karar in ("ÇOK KAZANDIRDI", "ÇOK KAYBETTİRDİ", "aynı sonuç, çok PAHALI", "aynı"):
        grup = [s for s in satirlar if s["karar"] == karar]
        print(f"  {karar:<24} {len(grup):>3}  {', '.join(s['id'] for s in grup)}")

    cok_konulu = [s for s in satirlar if ";" in s["uzmanlar"]]
    tek_konulu = [s for s in satirlar if s["uzmanlar"] and ";" not in s["uzmanlar"]]
    for baslik, grup in (("İki uzmana giden talepler", cok_konulu), ("Tek uzmana giden talepler", tek_konulu)):
        if grup:
            print(f"\n{baslik} ({len(grup)}): token tek {sum(s['tek_token'] for s in grup) / len(grup):,.0f} → "
                  f"çok {sum(s['cok_token'] for s in grup) / len(grup):,.0f};  süre tek "
                  f"{sum(s['tek_sn'] for s in grup) / len(grup):.1f} sn → çok {sum(s['cok_sn'] for s in grup) / len(grup):.1f} sn")
    return satirlar


def main() -> int:
    parser = argparse.ArgumentParser(description="Tek ajan ↔ çok ajan karşılaştırması")
    parser.add_argument("--model", default="yerel", choices=["yerel", "bulut", "guclu"])
    parser.add_argument("--set", default="test_seti", choices=["test_seti", "ortak_set", "alan"])
    parser.add_argument("--id", default="", help="sadece bu satırlar, virgülle")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--tekrar", type=int, default=1, help="her mod kaç kez çalışsın (yerel model oynaktır)")
    parser.add_argument("--tek", help="kaydedilmiş tek ajan sonucu (calistir.py CSV); verilirse çalıştırılmaz")
    parser.add_argument("--cok", help="kaydedilmiş çok ajan sonucu (calistir.py CSV)")
    parser.add_argument("--temel-cizgi", action="store_true",
                        help="1. koşuları eval/temel_cizgi/hafta5_tek_* ve hafta5_cok_* olarak kaydet")
    args = parser.parse_args()

    if args.tek and args.cok:
        tek_kosular, cok_kosular = [dosyadan_oku(args.tek, args.set)], [dosyadan_oku(args.cok, args.set)]
        ortak = {r["id"] for r in tek_kosular[0]} & {r["id"] for r in cok_kosular[0]}
        tek_kosular = [[r for r in tek_kosular[0] if r["id"] in ortak]]
        cok_kosular = [[r for r in cok_kosular[0] if r["id"] in ortak]]
    else:
        satirlar = satirlari_sec(args.set, args.id, args.limit)
        print(f"Karşılaştırma: {args.set} ({len(satirlar)} satır), model={args.model}, tekrar={args.tekrar}")
        tek_kosular = calistir_mod("tek", satirlar, args.model, args.tekrar)
        cok_kosular = calistir_mod("cok", satirlar, args.model, args.tekrar)
        damga = f"{datetime.now():%Y%m%d_%H%M%S}"
        for mod, kosular in (("tek", tek_kosular), ("cok", cok_kosular)):
            for i, k in enumerate(kosular, 1):
                sonuclari_kaydet(k, EVAL_KLASORU / "sonuclar" / f"{args.set}_{args.model}_{mod}_{damga}_k{i}.csv")
            if args.temel_cizgi and not args.id and not args.limit:
                sonuclari_kaydet(kosular[0], EVAL_KLASORU / "temel_cizgi" / f"hafta5_{mod}_{args.set}_{args.model}.csv")
        print(f"Koşu dosyaları: eval/sonuclar/{args.set}_{args.model}_{{tek,cok}}_{damga}_k*.csv")

    satirlar = rapor(tek_kosular, cok_kosular)
    dosya = EVAL_KLASORU / "sonuclar" / f"karsilastir_{datetime.now():%Y%m%d_%H%M%S}.csv"
    sonuclari_kaydet(satirlar, dosya)
    print(f"\nSatır satır tablo: {dosya.relative_to(EVAL_KLASORU.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
