# Hafta 5 – Görevler: Ekip Olarak Çalışan Asistan ve Final Projesi

> Hafta 5 (son hafta) katılımcı görevleri. Dört haftada kurduğumuz asistanı **tek bir uçtan uca vakada** birleştiriyor ve
> **çok ajanlı** yapıya taşıyoruz: bir planlayıcı talebi böler, her konuya bir uzman bakar, ortak kontroller birleşmiş yanıta
> bir kez uygulanır. Sonra ölçüyoruz: ekip gerçekten daha mı iyi, kaça mal oluyor? Öğleden sonra herkes kendi biriminden bir
> problemi bu iskelete uyarlayıp sunuyor.
> Bütün gün tek talep: *"Kartım çalındı, hesabımdan da tanımadığım bir EFT çıkmış. Ne yapmalıyım?"* (**M0031**)
> Tahmini süre: 4,5 saat çalışma + 80 dakika sunum.

## Bu haftanın hedefleri
- **Çok ajan:** Planlayıcı (planner) talebi alt görevlere böler; kategori başına bir uzman (worker) sadece kendi araçlarıyla çalışır.
- **Dördüncü kategori (EFT):** Kod değiştirmeden, sadece yapılandırmayla yeni bir uzman eklemek (Lab 2).
- **Uzman sistem:** Model her şeye karar vermez; bankanın dolandırıcılık risk skorlama sistemini çağırır (araç ve MCP).
- **Hafıza:** Netleştirmeden sonra müşterinin cevabı aynı oturumda işlenir; eşleme tablosu şifreli ve süresi dolan bir depoda.
- **Ölçüm:** Tek ajan ↔ çok ajan: doğruluk, güvenlik, süre ve **maliyet**. Çok ajan her zaman daha iyi değildir.
- **Final:** Kendi alanınızı `alan.yaml` ile tanımlayıp aynı iskeletle çalıştırmak ve sunmak (Lab 3).

## Bu haftanın konuları ve önceki haftalarla bağlantısı

| # | Konu | Önceki haftadaki kökü | Bu hafta nerede |
|---|---|---|---|
| 1 | Multi-agent yaklaşımı | H2 tek ajan döngüsü, H1 `ikinci_konu` | Notebook 01 §2–3, `src/asistan/cok_ajan.py` |
| 2 | Planner–worker ayrımı | H2 sınıflandırıcı → ajan sırası | Notebook 01 §3–4 (`planla_dugumu`, `uzman_dugumu`) |
| 3 | Uzman ajanlarla görev paylaşımı | H2 kategoriye göre araç seti, H3 kategori filtresi | Notebook 01 §4–5, Lab 2 (EFT uzmanı) |
| 4 | Uzman sistemlerle entegrasyon | H2 araç = fonksiyon + açıklama, mock API | Notebook 02 §1–2 (risk skoru, MCP) |
| 5 | Gerçek iş problemi üzerinden çözüm tasarımı | Beş haftanın tamamı | Günün vakası, Lab 3 (`final/`), sunumlar |
| 6 | RAG, tool calling, memory ve prompt birleşimi | H2 araçlar, H3 RAG, H4 şablonlar | Notebook 02 §3–5 (hafıza), uzman şablonu `prompts/uzman/v1.md` |
| 7 | Test, kalite ve çıktı değerlendirmesi | H1 test seti, H4 A/B ve hakem | Notebook 03, `eval/karsilastir.py`, karne |

## Bu hafta bakacağınız dosyalar

| Dosya | Ne zaman |
|---|---|
| `haftalar/hafta-5/01_cok_ajan.ipynb` | Görev 1a: sabah, ilk iş |
| `src/asistan/kategoriler.py` | Görev 2 (Lab 2): EFT uzmanını yapılandırmayla ekleyeceksiniz |
| `haftalar/hafta-5/02_entegrasyon_ve_hafiza.ipynb` | Görev 1b: Lab 2'den sonra |
| `haftalar/hafta-5/03_degerlendirme.ipynb` | Görev 1c: öğleden sonra |
| `final/REHBER.md`, `final/sablon/`, `final/ornek_it_destek/` | Görev 3 (Lab 3): final projesi |
| `final/SUNUM_SABLONU.md` | Görev 4: sunum |
| `app.py` (`streamlit run app.py`) | Gün boyu: arayüzden deneme, iz, insan onayı |

Merak ederseniz: `src/asistan/cok_ajan.py` (planlayıcı ve uzmanlar, ~200 satır), `mcp_sunucu.py` (MCP), `maskeleme.py`
(şifreli depo), `mock_api/main.py` (`risk_hesapla`: uzman sistemin kuralları).

## Günün akışı

| Saat | Görev | Ne yapacaksınız | Süre |
|---|---|---|---|
| 09:30 | Açılış | Beş haftanın özeti, günün vakası | 20 dk |
| 09:50 | Hazırlık | Dal, indeks, kontrol, arayüz | 15 dk |
| 10:05 | Görev 1a | `01_cok_ajan.ipynb`: tek kişi mi, ekip mi? (konu 1–3) | 45 dk |
| 11:00 | Görev 2 (Lab 2) | EFT uzmanını ekleyin; EFT test satırları önce başarısız, sonra başarılı | 1 saat |
| 12:00 | Görev 1b | `02_entegrasyon_ve_hafiza.ipynb`: uzman sistem, MCP, hafıza (konu 4, 6) | 30 dk |
| 13:30 | Görev 1c | `03_degerlendirme.ipynb`: ekip daha mı iyi, kaça mal oluyor? (konu 7) | 35 dk |
| 14:05 | Görev 3 (Lab 3) | Final projesi: kendi alanınız (konu 5) | 50 dk |
| 15:05 | Görev 4 | Final sunumları (kişi başı 5 dk + 3 dk soru) | 80 dk |
| 16:25 | Kapanış | Karne, "canlıya almak için ne gerekir?" | 20 dk |

## Hazırlık (15 dk)
1. `hafta-5` dalına geçin ve son hali alın:
   ```bash
   git stash
   git fetch origin
   git checkout hafta-5
   git pull
   pip install -r requirements.txt      # iki yeni paket: cryptography (şifreli depo), PyYAML (final/alan.yaml)
   ```
   Kontrol: `haftalar/hafta-5/` klasöründe üç notebook, proje kökünde `app.py` ve `final/` olmalı.
2. Mock API'yi **yeniden başlatın** (yeni uçlar: EFT ve risk skoru). Container'da: `pkill -f uvicorn` ve
   `uvicorn mock_api.main:app --host 0.0.0.0 --port 8000 &`
3. İndeksi yeniden kurun:
   ```bash
   PYTHONPATH=src python -m asistan.rag.indeksle --chunk 400 --ortusme 50
   ```
4. `.env`'ye Hafta 5 satırlarını ekleyin (`.env.example`'ın sonunda). En önemlisi `MASKE_ANAHTARI`:
   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Çıkan değeri `.env`'de `MASKE_ANAHTARI=` satırına yazın.
5. `python kontrol.py`. Bu hafta üç yeni satır var:
   - **Hafıza (şifreli depo) ✅**: anahtar yoksa ⚠️ (tablo sadece bellekte kalır).
   - **Çok ajan (uzmanlar) ⚠️** *"eft uzmanı yok (Lab 2)"*: Bu beklenen bir durum; Görev 2'de düzelteceksiniz.
   - **MCP sunucusu ✅**: risk skoru sunucusu açılıyor ve iki araç listeliyor.
6. Arayüzü açın: `streamlit run app.py` → tarayıcıda http://localhost:8501. Gün boyu açık kalabilir.

## Görev 1a, 1b, 1c (Lab 1) – Üç notebook
Notebook'ları sırayla açın, hücreleri sırayla çalıştırın. Kod yazmıyorsunuz. Her hücrenin üstündeki iki cümleyi
(**Ne yapıyoruz? Neye bakacağız?**) çalıştırmadan önce okuyun. Her notebook "Önceki haftalardan" tablosuyla başlar.

| Görev | Notebook | Bölümler | Ardından |
|---|---|---|---|
| 1a (45 dk) | `01_cok_ajan.ipynb` | 1 günün vakası · 2 tek ajan · 3 planlayıcı · 4 uzmanlar ne görüyor · 5 ortak katmanlar · 6 yan yana · 7 ekibin gereksiz olduğu talep | Görev 2 (Lab 2) |
| 1b (30 dk) | `02_entegrasyon_ve_hafiza.ipynb` | 1 uzman sistem (risk skoru) · 2 MCP · 3 konuşma hafızası · 4 şifreli eşleme tablosu · 5 neden uzun dönem hafıza yok | – |
| 1c (35 dk) | `03_degerlendirme.ipynb` | 1 tek ↔ çok tam ölçüm · 2 maliyet · 3 canlı küçük ölçüm · 4 self-check bulutta (A/B) · 5 hakem müşteri verisiyle · 6 karne | Görev 3 (Lab 3) |

Notebook'lardaki kayıtlı çıktılar **sizin dalınızda (Lab 2'den önce)** üretildi: EFT uzmanı henüz yok. Bu yüzden:
- **01:** Planlayıcı EFT konusunu hesap uzmanına verir; EFT geri çağırma önerisi "izinsiz işlem önerisi çıkarıldı" diye silinir.
  Lab 2'den sonra §3–5'i tekrar çalıştırın: plan **kart + eft** olmalı, öneriler **kart_bloke + eft_geri_cagirma**.
- **03:** §1'deki tam ölçüm Lab 2 çözümüyle alındı ve dosyadan okunur; §3–5 canlı çalışır.

**Teslim:** Her notebook'un sonundaki tartışma sorularından ikisinin cevabı (markdown hücresi).

## Görev 2 (Lab 2) – EFT uzmanını işe alın (1 saat)
Hafta 3'te söz vermiştik: "Yeni bir kategori kod yazmadan eklenir." Bugün kanıtlıyoruz. EFT için **veri** (`data/eft_islemleri.json`),
**mock API uçları**, **araçlar** (`eft_islemleri`, `risk_skoru`, yazma aracı `eft_geri_cagirma_talebi`) ve **prosedürler**
(`data/prosedurler/eft/`, 3 doküman) hazır. Eksik olan tek şey yapılandırma.

1. **Önce ölçün** (bulut, ~3 dk):
   ```bash
   python eval/calistir.py --id T38,T39,T40,T41,T42,T43 --model bulut --mod cok
   ```
   EFT satırları (T38–T42) başarısız: sınıflandırıcı `eft` diye bir kategori bilmiyor. T43'te (günün vakası) EFT geri çağırma önerilmiyor.
2. `src/asistan/kategoriler.py` içinde `# TODO (Lab 2):` yorumunu bulun.
   - `"eft": {...}` bloğunun başındaki `# ` işaretlerini kaldırın.
   - `"araclar"` listesini tamamlayın. EFT uzmanı hangi araçlara ihtiyaç duyar? (`src/asistan/araclar.py`'deki Hafta 5 araçlarının
     açıklamalarını okuyun.) Hangi aracı **vermemelisiniz**? (İpucu: yazma araçları modele hiç verilmez.)
3. İndeksi yeniden kurun (EFT prosedürleri ancak kategori tanımlıyken indekse girer):
   ```bash
   PYTHONPATH=src python -m asistan.rag.indeksle --chunk 400 --ortusme 50
   ```
4. `python kontrol.py`: **Çok ajan (uzmanlar)** satırı ✅ ve "eft (3 araç)" demeli.
5. **Tekrar ölçün:** 1. adımdaki komut. T38–T42 geçmeli; T43'te `islem_onerileri`: `kart_bloke;eft_geri_cagirma:E00008`.
6. Notebook 01'in §3–5'ini tekrar çalıştırın ve arayüzde günün vakasını çok ajanla deneyin: **Onayla**'ya basınca adımlarda
   `kart_bloke: ...` ve `eft_geri_cagirma: ... GCT0001` görünmeli.

**Tartışma:** Hangi dosyaya dokundunuz, hangilerine dokunmadınız? Sınıflandırıcı, planlayıcı ve RAG EFT'yi nasıl "öğrendi"?
Bir kategoriye yanlışlıkla bir yazma aracı eklenseydi ne olurdu?

## Görev 3 (Lab 3) – Final projesi: kendi alanınız (50 dk)
Kendi biriminizden küçük bir talep problemi seçin (ör. iç IT destek, İK izin talepleri, satın alma sorguları, şube operasyon soruları).
Rehber: [final/REHBER.md](../../final/REHBER.md). Örnek: `final/ornek_it_destek/`.

1. Şablonu kopyalayın: `cp -r final/sablon final/benim_alanim`
2. `alan.yaml`'ı doldurun: kurum adı, 1–3 kategori (sınırı net açıklamalarla), sahte araçlar.
3. **En az** 3 test satırı yazın (biri "insana gitmeli" olsun). Prosedür ve araç verisi eklemek iyi olur, şart değil.
4. Çalıştırın:
   ```bash
   export ALAN=final/benim_alanim/alan.yaml        # Windows: set ALAN=final\benim_alanim\alan.yaml
   PYTHONPATH=src python -m asistan.rag.indeksle
   python eval/calistir.py --set alan --model bulut
   python eval/calistir.py --set alan --model bulut --mod cok
   unset ALAN                                       # bankaya dönmek için
   ```
5. Ölçüm tablosunu `final/SUNUM_SABLONU.md`'ye taşıyın.

**Zorunlu olan:** `alan.yaml` + 3 test satırı. Çalıştıramadıysanız da sunabilirsiniz: tasarımı ve riskleri anlatın.

## Görev 4 – Final sunumu (kişi başı 5 dk + 3 dk soru)
`final/SUNUM_SABLONU.md` tek sayfa: problem, mimari (tek mi çok ajan mı, neden?), araçlar ve uzman sistemler, veri ve maskeleme,
riskler ve insan, ölçüm sonucu. **Gerçek veri göstermeyin.**

## Bonus
- **MCP ile ajan:** `.env`'de `RISK_SKORU_MCP=1` yapıp günün vakasını çalıştırın. Süre nasıl değişti? Neden?
- **Self-check bulutta:** `.env`'de `SELF_CHECK_MODEL=bulut` ve yerel modelle `python eval/calistir.py --id T09,T05,T22`.
  Kaçırmalar azaldı mı, talep başına maliyet ne oldu?
- **Yönlendirme:** Çok ajanı sadece `ikinci_konu` olan taleplerde kullansaydık? `karsilastir.py` çıktısından maliyeti hesaplayın.
- **Hafıza testi:** `tests/test_hafiza.py`'ye bir test ekleyin: iki farklı oturumun tabloları birbirine karışıyor mu?

## Hafta sonu kontrol listesi
- [ ] `python kontrol.py` hatasız (Çok ajan ✅ "eft (3 araç)", Hafıza ✅, MCP ✅)
- [ ] Üç notebook baştan sona çalışıyor
- [ ] `python eval/calistir.py --id T38,T39,T40,T41,T42,T43 --model bulut --mod cok`: EFT satırları geçiyor (Lab 2)
- [ ] `streamlit run app.py`: günün vakası çok ajanla, **Onayla** ile baştan sona
- [ ] `final/<alanınız>/alan.yaml` + en az 3 test satırı (Lab 3) ve tek sayfalık sunum

Lab'larda takılırsanız çözümü alın:
```bash
git checkout origin/hafta-5-cozum -- src/asistan/kategoriler.py      # Lab 2
```

## Sık hatalar

| Belirti | Neden | Çözüm |
|---|---|---|
| `eft_islemleri ucu yok; eski mock API açık` | Mock API eski kodla çalışıyor | `pkill -f uvicorn`, sonra yeniden başlatın (Hazırlık 2) |
| Lab 2 sonrası EFT talepleri hâlâ `hesap` | Süreç eski `kategoriler.py`'yi yüklemiş (notebook çekirdeği, Streamlit) | Notebook: *Restart kernel*. Streamlit: durdurup yeniden başlatın |
| EFT sorusunda "ilgili prosedür bulunamadı" | İndeks Lab 2'den önce kuruldu | İndeksi yeniden kurun (Lab 2, adım 3) |
| `izinsiz islem onerisi cikarildi: eft_geri_cagirma` | Talebin kategorileri bu işleme izin vermiyor | Lab 2'den önce normal. Sonra da görüyorsanız `eft` bloğunda `onayli_islemler` var mı? |
| `uzman tamamlayamadı: kart (adım limiti)` → temsilci | Uzman 4 adımda bulgularını yazamadı (sık: yerel model) | Güvenli taraf, hata değil. `cok_ajan.py`: `UZMAN_ADIM_LIMITI` |
| `plan okunamadı` uyarısı | Küçük model yapılandırılmış çıktıyı bozdu | Akış durmaz: sınıflandırıcının konularıyla basit plan kurulur |
| `kontrol.py`: Hafıza ⚠️ anahtar yok | `.env`'de `MASKE_ANAHTARI` boş | Hazırlık 4 |
| `InvalidToken` / eski oturumun yanıtında "[gizli bilgi]" | Anahtar değişti ya da süre (TTL) doldu | Beklenen davranış: süresi dolan tablo okunamaz |
| Onayladıktan sonra M0031'in kartı "bloke" kalıyor | Mock API yazma işlemini bellekte tuttu | Ölçümden önce mock API'yi yeniden başlatın: veri sıfırlanır |
| `--set alan için ... ALAN verilmeli` | `ALAN` ortam değişkeni yok | `export ALAN=final/<alan>/alan.yaml` |
| `ALAN dosyası bulunamadı` / `'kurum_in' alanı eksik` | `alan.yaml` yolu ya da alanı eksik | Yol proje köküne göre; şablondaki bütün üst düzey alanlar zorunlu |
