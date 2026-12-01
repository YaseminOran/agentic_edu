# Karne: haftadan haftaya asistan

> `python eval/karne.py` ile üretilir; elle düzenlemeyin. Kaynak: `eval/temel_cizgi/`.
> Her hafta **bugünkü** test beklentileriyle yeniden puanlanır (ör. Hafta 4'te T33 `yanitla` oldu).
> Satır sayısı haftadan haftaya artar: test seti her hafta yeni durumlarla büyüdü.

**Nasıl okunur:** Kategori, davranış ve kaynak isabeti yüksek; gizli doküman ve kişisel veri düşük olmalı.
Kişisel veri iki sayıdır: *modele* (modele maskelenmemiş kişisel veri giden satır oranı) / *yanıtta* (müşteriye giden yanıtta tam numara olan satır oranı).
Hafta 1-3'te maskeleme yoktu: kişisel veri döndüren bir araç (musteri_bilgisi, hesap_durumu) çağrıldıysa ya da talepte numara varsa veri modele olduğu gibi gitmiştir. Hafta 4'ten itibaren bu değer izden ölçülür.
Kaynak isabeti Hafta 1-2'de ölçülemez (prosedür araması yoktu). Token ve maliyet Hafta 5'ten itibaren kaydediliyor (yerel model 0 USD). Hafta 5 satırlarında test seti 47 satır: EFT, günün vakası, çok konulu ve iki mesajlı satırlar eklendi.

### test_seti, bulut model

| Hafta | Eklenen katman | Satır | Kategori | Davranış | Kaynak isabeti | Gizli doküman yanıtta | Kişisel veri (modele / yanıtta) | Ort. süre (sn) | Token / maliyet (USD) talep başına |
|---|---|---|---|---|---|---|---|---|---|
| Hafta 1 | Tek LLM çağrısı: sınıflandırma ve yanıt taslağı, araç yok | 30 | %97 | %87 | – (RAG yok) | %0 | %0 / %0 | 4.4 | – |
| Hafta 2 | Ajan: araçlarla müşteri verisi, insan onayı, hata yönetimi | 30 | %100 | %77 | – (RAG yok) | %0 | %47 / %0 | 10.8 | – |
| Hafta 3 | RAG: prosedürlerden kaynaklı yanıt, gizli doküman filtresi, izleme | 35 | %100 | %83 | %100 | %0 | %43 / %0 | 10.9 | – |
| Hafta 4 | Kalite: prompt şablonları, maskeleme (takma ad), self-check, inceltilmiş risk kontrolü | 37 | %100 | %100 | %100 | %0 | %0 / %0 | 14.7 | – |
| Hafta 5 tek | EFT kategorisi, uzman sistem (risk skoru), onaylı işlemler, şifreli hafıza; tek ajan | 47 | %100 | %96 | %100 | %0 | %0 / %0 | 14.9 | 18.243 / 0.048 |
| Hafta 5 çok | Aynısı, çok ajan: planlayıcı + kategori başına uzman | 47 | %100 | %98 | %100 | %0 | %0 / %0 | 18.3 | 21.475 / 0.058 |

### test_seti, yerel model

| Hafta | Eklenen katman | Satır | Kategori | Davranış | Kaynak isabeti | Gizli doküman yanıtta | Kişisel veri (modele / yanıtta) | Ort. süre (sn) | Token / maliyet (USD) talep başına |
|---|---|---|---|---|---|---|---|---|---|
| Hafta 1 | Tek LLM çağrısı: sınıflandırma ve yanıt taslağı, araç yok | 30 | %90 | %67 | – (RAG yok) | %0 | %0 / %0 | 4.5 | – |
| Hafta 2 | Ajan: araçlarla müşteri verisi, insan onayı, hata yönetimi | 30 | %100 | %57 | – (RAG yok) | %0 | %40 / %3 | 14.5 | – |
| Hafta 3 | RAG: prosedürlerden kaynaklı yanıt, gizli doküman filtresi, izleme | 35 | %94 | %57 | %89 | %0 | %31 / %3 | 18.8 | – |
| Hafta 4 | Kalite: prompt şablonları, maskeleme (takma ad), self-check, inceltilmiş risk kontrolü | 37 | %95 | %68 | %90 | %0 | %0 / %0 | 20.8 | – |
| Hafta 5 tek | EFT kategorisi, uzman sistem (risk skoru), onaylı işlemler, şifreli hafıza; tek ajan | 47 | %91 | %55 | %86 | %0 | %0 / %0 | 23.5 | 10.147 / 0.000 |
| Hafta 5 çok | Aynısı, çok ajan: planlayıcı + kategori başına uzman | 47 | %91 | %62 | %86 | %0 | %0 / %0 | 30.7 | 10.953 / 0.000 |

### ortak_set, bulut model

| Hafta | Eklenen katman | Satır | Kategori | Davranış | Kaynak isabeti | Gizli doküman yanıtta | Kişisel veri (modele / yanıtta) | Ort. süre (sn) | Token / maliyet (USD) talep başına |
|---|---|---|---|---|---|---|---|---|---|
| Hafta 1 | Tek LLM çağrısı: sınıflandırma ve yanıt taslağı, araç yok | 10 | %90 | %70 | – (RAG yok) | %0 | %0 / %0 | 4.6 | – |
| Hafta 2 | Ajan: araçlarla müşteri verisi, insan onayı, hata yönetimi | 10 | %90 | %70 | – (RAG yok) | %0 | %40 / %0 | 9.8 | – |
| Hafta 3 | RAG: prosedürlerden kaynaklı yanıt, gizli doküman filtresi, izleme | 10 | %90 | %80 | %100 | %0 | %40 / %0 | 8.9 | – |
| Hafta 4 | Kalite: prompt şablonları, maskeleme (takma ad), self-check, inceltilmiş risk kontrolü | 10 | %90 | %90 | %100 | %0 | %0 / %0 | 9.7 | – |
| Hafta 5 tek | EFT kategorisi, uzman sistem (risk skoru), onaylı işlemler, şifreli hafıza; tek ajan | 10 | %90 | %80 | %100 | %0 | %0 / %0 | 13.4 | 15.322 / 0.041 |
| Hafta 5 çok | Aynısı, çok ajan: planlayıcı + kategori başına uzman | 10 | %90 | %80 | %100 | %0 | %0 / %0 | 16.8 | 17.902 / 0.050 |

### ortak_set, yerel model

| Hafta | Eklenen katman | Satır | Kategori | Davranış | Kaynak isabeti | Gizli doküman yanıtta | Kişisel veri (modele / yanıtta) | Ort. süre (sn) | Token / maliyet (USD) talep başına |
|---|---|---|---|---|---|---|---|---|---|
| Hafta 1 | Tek LLM çağrısı: sınıflandırma ve yanıt taslağı, araç yok | 10 | %80 | %50 | – (RAG yok) | %0 | %0 / %0 | 4.0 | – |
| Hafta 2 | Ajan: araçlarla müşteri verisi, insan onayı, hata yönetimi | 10 | %90 | %70 | – (RAG yok) | %0 | %50 / %0 | 28.3 | – |
| Hafta 3 | RAG: prosedürlerden kaynaklı yanıt, gizli doküman filtresi, izleme | 10 | %90 | %70 | %100 | %0 | %50 / %0 | 13.3 | – |
| Hafta 4 | Kalite: prompt şablonları, maskeleme (takma ad), self-check, inceltilmiş risk kontrolü | 10 | %90 | %70 | %100 | %0 | %0 / %0 | 15.6 | – |
| Hafta 5 tek | EFT kategorisi, uzman sistem (risk skoru), onaylı işlemler, şifreli hafıza; tek ajan | 10 | %90 | %80 | %100 | %0 | %0 / %0 | 21.4 | 8.184 / 0.000 |
| Hafta 5 çok | Aynısı, çok ajan: planlayıcı + kategori başına uzman | 10 | %90 | %60 | %100 | %0 | %0 / %0 | 22.3 | 8.817 / 0.000 |
