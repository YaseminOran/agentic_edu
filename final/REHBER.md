# Final projesi: kendi alanınızı kod yazmadan eklemek (Hafta 5, Lab 3)

> Beş haftada Örnek Bank için kurduğumuz iskelet (sınıflandırma → ajan/uzmanlar → araçlar → RAG → taslak →
> maskeleme → self-check → risk → insan onayı → iz → ölçüm) bir **alan tanımıyla** başka bir işe uyarlanır.
> Kod değişmez: değişen tek şey bir YAML dosyası, birkaç Markdown ve JSON dosyası.
> Örnek: [ornek_it_destek/](ornek_it_destek/) (iç IT destek: 2 kategori, 3 prosedür, 2 sahte araç, 8 test satırı).

## 1. Bir alan neden oluşur?

| Dosya | Ne işe yarar | Bankadaki karşılığı (Hafta) |
|---|---|---|
| `alan.yaml` | Kurum adı, kategoriler, her kategorinin araçları, dosya yolları | `src/asistan/kategoriler.py` (H2) |
| `kurallar.md` | Ne zaman reddedilir / aktarılır / netleştirilir / yanıtlanır + hazır cümleler | `prompts/kurallar.md` (H4) |
| `uslup.md` | Üslup ve yasak ifadeler (self-check bunları arar) | `prompts/banka_dili.md` (H4) |
| `prosedurler/<kategori>/*.md` | Asistanın kaynak göstereceği dokümanlar | `data/prosedurler/` (H3) |
| `veri/*.json` | Sahte araçların verisi; her kayıtta `kullanici_no` | `data/*.json` + mock API (H2) |
| `test_seti.csv` | Ölçüm: her satır bir talep ve beklenen davranış | `eval/test_seti.csv` (H1) |

Ortak kalanlar (dokunmayın): istem şablonları (`prompts/`), maskeleme, self-check, risk kontrolü, insan onayı,
iz, tek ajan / çok ajan akışı. Kurum adı istemlere `{kurum}` / `{kurum_in}` yer tutucusuyla girer.

## 2. Adım adım (yaklaşık 45 dakika)

```bash
cp -r final/sablon final/benim_alanim          # 1. şablonu kopyalayın
# 2. final/benim_alanim/ içindeki <...> yerlerini doldurun (aşağıdaki kontrol listesine bakın)
python final/alan_kontrol.py final/benim_alanim/alan.yaml   # 3. dosyaları denetleyin (model çağırmaz)
export ALAN=final/benim_alanim/alan.yaml       # 4. iskeleti bu alana çevirin (Windows: set ALAN=...)
PYTHONPATH=src python -m asistan.rag.indeksle  # 5. prosedür indeksi (alanın kendi klasörüne; doküman yoksa boş kurulur)
python eval/calistir.py --set alan             # 6. ölçün (tek ajan)
python eval/calistir.py --set alan --mod cok   # 7. çok ajan
streamlit run app.py                           # 8. arayüzde deneyin (müşteri no yerine K0001 gibi kullanıcı no)
unset ALAN                                     # bankaya dönmek için
```

En az hedef (zorunlu olan): `alan.yaml` + 3 test satırı. Prosedür ve araç eklemek iyi olur, şart değil.
Tek ↔ çok ajan karşılaştırması anlamlı olsun istiyorsanız en az **2 kategori** ve iki kategoriyi birden soran
**1 test satırı** (`ikinci_konu` dolu) gerekir; tek kategoride iki mod aynı işi yapar, sadece maliyet farklı çıkar.
Adım adım anlatım: `haftalar/hafta-5/GOREVLER.md`, Görev 3.

## 3. Kontrol listesi

- [ ] **Gerçek veri yok.** Ad, numara, e-posta hepsi sentetik (`@ornek.test`, `9999...`).
- [ ] Her kategorinin `aciklama`sı sınırı net söylüyor ("X girer, Y girmez"). Sınıflandırıcı sadece buna bakar.
- [ ] Her aracın açıklamasında **ne zaman kullan / ne zaman kullanma** var (Hafta 2).
- [ ] Araç verisinde her kaydın `kullanici_no` alanı var. Kullanıcı numarası aracın parametresi değildir (kural 6).
- [ ] Kişisel veri alanlarının adı maskelemenin tanıdığı adlardan: `ad_soyad`, `eposta`, `telefon`, `tckn`, `iban`, `kart_no`.
- [ ] Prosedür dosyasının başında `kategori`, `baslik`, `gizlilik` (`musteri` = kullanıcıya açık, `ic` = sadece çalışana), `guncelleme_tarihi` var; kategori klasör adıyla aynı.
- [ ] `kurallar.md`'de dört hazır cümle var: `temsilci`, `netlestir`, `reddet`, `kapsam_disi`.
- [ ] Test setinde en az bir "insana gitmeli" satırı var (riskli olanı kaçırıyor muyuz?).
- [ ] `python final/alan_kontrol.py final/<klasör>/alan.yaml` → `✅ Dosyalar tamam`.

## 4. Sınırlar (bu şablonun ilk sürümü)

- **Yazma işlemleri yok.** Alanlarda iade, bloke gibi onaylı işlemler tanımlanamaz; asistan sadece okur, yanıtlar,
  aktarır. Sonraki adım: `kategoriler.py`'deki `ONAYLI_ISLEMLER` gibi bir bölüm ve bir yazma aracı.
- **Sahte araçlar JSON dosyasından okur.** Gerçek sisteme bağlamak için araç bir HTTP servisini çağırmalı
  (Örnek Bank'ta `mock_api/` + `araclar.py`). Bu adım kod ister.
- İstem şablonlarının bazı cümleleri bankacılık dili taşır ("müşteri"). Daha derin uyarlama için `prompts/`
  altına yeni bir sürüm yazılır ve A/B testiyle ölçülür (Hafta 4).

## 5. Sunum

Tek sayfalık şablon: [SUNUM_SABLONU.md](SUNUM_SABLONU.md). Ölçüm sonucunu `calistir.py` çıktısından alın:
davranış doğruluğu, kaçan riskli talep, kişisel veri sızıntısı, talep başına süre ve maliyet.
