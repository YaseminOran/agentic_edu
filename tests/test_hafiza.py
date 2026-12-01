"""Eşleme tablosunun şifreli, süresi dolan deposunun testleri (Hafta 5). Model veya servis gerekmez.
Çalıştırma:  python tests/test_hafiza.py
Testler geçici bir klasörde, geçici bir anahtarla çalışır; projedeki logs/maske_deposu.sqlite'a dokunmaz.
"""

import os
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cryptography.fernet import Fernet  # noqa: E402

from asistan import maskeleme  # noqa: E402

KART = "9999 0000 0000 0007"


def gecici_depo(ttl_dk: str = "30") -> None:
    """Testi gerçek depodan ayırır: geçici dosya, geçici anahtar, boş bellek."""
    maskeleme.DEPO_DOSYASI = Path(tempfile.mkdtemp()) / "depo.sqlite"
    os.environ["MASKE_ANAHTARI"] = Fernet.generate_key().decode()
    os.environ["MASKE_TTL_DK"] = ttl_dk
    maskeleme._TABLOLAR.clear()


def test_surec_yeniden_baslasa_da_tablo_bulunur():
    gecici_depo()
    with maskeleme.maske_oturumu("o1"):
        assert maskeleme.metni_maskele(f"Kartım {KART}") == "Kartım [KART_1]"
    maskeleme._TABLOLAR.clear()  # süreç kapandı: bellek boş
    with maskeleme.maske_oturumu("o1"):
        assert maskeleme.geri_cevir("[KART_1] bloke edilecek") == "0007 ile biten kartınız bloke edilecek"


def test_depoda_duz_metin_yok():
    gecici_depo()
    with maskeleme.maske_oturumu("o2"):
        maskeleme.metni_maskele(f"Kartım {KART}")
    with sqlite3.connect(maskeleme.DEPO_DOSYASI) as baglanti:
        ham = baglanti.execute("SELECT sifreli FROM tablolar").fetchone()[0]
    assert b"9999" not in ham and b"KART" not in ham, "depoda şifrelenmemiş veri var"


def test_suresi_dolan_tablo_silinir():
    gecici_depo(ttl_dk="0")  # süre 0 dakika: yazıldığı anda dolmuş sayılır
    with maskeleme.maske_oturumu("o3"):
        maskeleme.metni_maskele(f"Kartım {KART}")
    maskeleme._TABLOLAR.clear()
    time.sleep(0.01)
    assert maskeleme.depodan_oku("o3") is None
    with maskeleme.maske_oturumu("o3"):  # tablo yok: takma ad geri çevrilemez
        assert maskeleme.geri_cevir("[KART_1]") == "[gizli bilgi]"


def test_yanlis_anahtarla_okunamaz():
    gecici_depo()
    with maskeleme.maske_oturumu("o4"):
        maskeleme.metni_maskele(f"Kartım {KART}")
    os.environ["MASKE_ANAHTARI"] = Fernet.generate_key().decode()  # anahtar değişti
    assert maskeleme.depodan_oku("o4") is None


def test_anahtar_yoksa_sadece_bellek():
    gecici_depo()
    os.environ["MASKE_ANAHTARI"] = ""
    with maskeleme.maske_oturumu("o5"):
        maskeleme.metni_maskele(f"Kartım {KART}")
    assert not maskeleme.DEPO_DOSYASI.exists(), "anahtar yokken depoya yazılmamalı"


if __name__ == "__main__":
    testler = [(ad, f) for ad, f in sorted(globals().items()) if ad.startswith("test_")]
    eski = {k: os.environ.get(k) for k in ("MASKE_ANAHTARI", "MASKE_TTL_DK")}
    hatali = 0
    for ad, test in testler:
        try:
            test()
            print(f"✅ {ad}")
        except AssertionError as e:
            hatali += 1
            print(f"❌ {ad}: {e}")
    for k, v in eski.items():  # ortamı geri koy
        os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    print(f"\n{len(testler) - hatali}/{len(testler)} test geçti")
    sys.exit(1 if hatali else 0)
