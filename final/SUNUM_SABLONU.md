# Final sunumu: <projenin adı>

> Tek sayfa, 5 dakika sunum + 3 dakika soru. Her başlık 2-4 madde. Sayılar `eval/calistir.py --set alan` çıktısından.

**Ad Soyad / Birim:** <...>

## 1. Problem
- Hangi iş, kimin sorunu? Bugün nasıl yapılıyor, ne kadar sürüyor?
- Asistan neyi yapacak, neyi **yapmayacak**? (kapsam dışı)

## 2. Mimari
- Tek ajan mı, çok ajan mı? Neden? (Çok ajan her zaman daha iyi değildir: ölçümünüz ne dedi?)
- Kategoriler (uzmanlar): <kategori_1: ...>, <kategori_2: ...>
- Akış: sınıflandır → (planla → uzmanlar) → taslak → self-check → risk → insan onayı

## 3. Araçlar ve uzman sistemler
| Araç | Ne getirir | Gerçekte hangi sisteme bağlanır? | Okuma / yazma |
|---|---|---|---|
| <arac_1> | ... | ... | okuma |

## 4. Veri ve prosedürler
- Hangi dokümanlar RAG'e girer? Hangileri iç (gizli) kalmalı?
- Hangi kişisel veriler var, nasıl maskeleniyor? Model hangi veriyi **hiç** görmemeli?

## 5. Riskler ve insan
- Hangi durumlar mutlaka insana gider? (aktarım / onay)
- Yanlış cevabın bedeli ne? Kötü niyetli kullanım nasıl olur?
- Canlıya almak için daha ne gerekir? (yetkilendirme, izleme, hukuk/uyum onayı, güvenlik testi)

## 6. Ölçüm sonucu
| Ölçüt | Tek ajan | Çok ajan |
|---|---|---|
| Davranış doğruluğu | % | % |
| Kaçan riskli talep (düşük iyi) | % | % |
| Kişisel veri sızıntısı (0 olmalı) | % | % |
| Ortalama süre / talep | sn | sn |
| Tahmini maliyet / talep | USD | USD |

- Bir başarılı, bir başarısız örnek talep (ve neden başarısız?).
- Bir sonraki adım: <...>
