"""Asistanın uçtan uca komut satırı demosu (Hafta 4, adım 10; Hafta 5'te çok ajan seçeneği).
Tek komut:  python demo.py  [--model bulut] [--mod cok]
Talebi ve müşteri numarasını yazarsınız; adımlar, kaynaklar ve yanıt okunur biçimde görünür. İnsan onayı
gerektiğinde terminalde evet/hayır sorulur. Arayüzlü hali: streamlit run app.py
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))  # "import asistan" için

from asistan import cevapla, onayla  # noqa: E402

ORNEK_TALEP = "Kartım çalındı, hesabımdan da tanımadığım bir EFT çıkmış. Ne yapmalıyım?"  # Hafta 5: günün vakası
ORNEK_MUSTERI = "M0031"
CIZGI = "─" * 70


def goster(sonuc: dict) -> None:
    """Asistanın çıktısını dört bölüm halinde yazar: adımlar, kaynaklar, karar, yanıt."""
    print(f"\n{CIZGI}\nADIMLAR")
    for i, adim in enumerate(sonuc["adimlar"], 1):
        print(f"  {i:>2}. {adim[:160]}")
    print(f"\nKAYNAKLAR  {', '.join(sonuc['kaynaklar']) or '-'}")
    print(f"KARAR      {sonuc['kategori']} / {sonuc['davranis']}"
          f"   araçlar: {', '.join(sonuc['kullanilan_araclar']) or '-'}"
          + (f"   uzmanlar: {', '.join(sonuc['uzmanlar'])}" if sonuc.get("uzmanlar") else ""))
    if sonuc.get("islem_onerileri"):
        print("ÖNERİLEN İŞLEMLER (onay bekliyor)  "
              + ", ".join(o["islem"] + (f" {o['kayit_no']}" if o["kayit_no"] else "") for o in sonuc["islem_onerileri"]))
    print(f"\nMÜŞTERİYE GİDEN YANIT\n  {sonuc['yanit'].replace(chr(10), chr(10) + '  ')}\n{CIZGI}")


def insan_onayi_iste(sonuc: dict) -> dict:
    """Temsilci rolündeki kullanıcıya sorar: evet, hayır ya da düzelt. Hayır ve düzeltme gerekçesi
    eval/geri_bildirim.csv'ye kaydedilir (test seti adayı olur)."""
    print("\nİNSAN ONAYI GEREKLİ (yukarıdaki yanıt henüz müşteriye gitmedi)")
    cevap = input("Onaylıyor musunuz? [e]vet / [h]ayır / [d]üzelt: ").strip().lower()[:1]
    if cevap == "e":
        return onayla(sonuc["oturum_id"], True, onaylayan="Demo Temsilcisi")
    if cevap == "d":
        duzeltilmis = input("Düzeltilmiş yanıt: ").strip()
        gerekce = input("Düzeltme gerekçesi: ").strip()
        return onayla(sonuc["oturum_id"], True, onaylayan="Demo Temsilcisi", gerekce=gerekce,
                      duzeltilmis_yanit=duzeltilmis)
    gerekce = input("Ret gerekçesi: ").strip()
    return onayla(sonuc["oturum_id"], False, onaylayan="Demo Temsilcisi", gerekce=gerekce)


def main() -> int:
    parser = argparse.ArgumentParser(description="Asistanı terminalde dene")
    parser.add_argument("--model", default="yerel", choices=["yerel", "bulut", "guclu"])
    parser.add_argument("--mod", default="tek", choices=["tek", "cok"], help="tek ajan ya da çok ajan (Hafta 5)")
    args = parser.parse_args()

    print(f"Örnek Bank müşteri asistanı (model: {args.model}, mod: {args.mod}). Çıkmak için talep yerine q yazın.")
    while True:
        try:
            talep = input(f"\nTalep [{ORNEK_TALEP}]: ").strip() or ORNEK_TALEP
            if talep.lower() == "q":
                return 0
            musteri_no = input(f"Müşteri no [{ORNEK_MUSTERI}]: ").strip().upper() or ORNEK_MUSTERI

            sonuc = cevapla(talep, musteri_no, model_turu=args.model, mod=args.mod)
            goster(sonuc)
            if sonuc["onay_bekliyor"]:
                sonuc = insan_onayi_iste(sonuc)
                goster(sonuc)
            elif sonuc["davranis"] == "netlestir":  # aynı oturumda müşteri cevap verir
                ek = input("\nMüşterinin cevabı (boş = geç): ").strip()
                if ek:
                    goster(cevapla(ek, musteri_no, model_turu=args.model, oturum_id=sonuc["oturum_id"], mod=args.mod))
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


if __name__ == "__main__":
    sys.exit(main())
