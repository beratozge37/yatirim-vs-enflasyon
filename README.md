# Hangi Yatırım Enflasyonu Yendi? (Kasım 2021 - Kasım 2026)

![Reel getiri](charts/reel_getiri.png)

| Araç | Nominal (100 TL) | Reel (100 TL) | Oynaklık % | En büyük düşüş % |
|---|---|---|---|---|
| Gram altın | 826.7 | 110.4 | 20.6 | -32.4 |
| BIST100 | 604.8 | 80.7 | 30.5 | -51.3 |
| Mevduat | 567.3 | 75.7 | 10.0 | -51.2 |
| Dolar | 400.0 | 53.4 | 14.3 | -46.9 |

## Bulgular
- İncelenen dört araçtan sadece gram altın reel kazanç sağladı.
- Dolar nominal olarak 4 katına çıktı ama alım gücü yaklaşık yarıya indi.
- Sonuçlar giriş ve çıkış tarihine çok duyarlı.

## Veri
TCMB EVDS (TÜFE, mevduat faizi), Yahoo Finance (USDTRY, ons altın, BIST100)

## Sınırlar
Temettü, komisyon ve alım-satım makası dahil değil. Mevduat stopajı %15 sabit kabul edildi ve yıllık faiz aylık olarak işletildi. Gram altın, ons vadeli fiyatından hesaplandı. Yatırım tavsiyesi değildir.

## Çalıştırma
1. pip install -r requirements.txt
2. .env dosyasına EVDS_API_KEY ekle
3. python src/veri_cek.py
4. python src/analiz.py
