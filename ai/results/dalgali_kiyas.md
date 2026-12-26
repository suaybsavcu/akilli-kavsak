# Dalgali trafikte kiyas

Ureten: `ai/src/dalgali_kiyas.py`. 10 trafik, her biri 1 saat; yogunluk 5 dakikada bir degisir. 5 sn'de bir karar, 3 sn sari, 1 sn all-red. Yolda kalan ve kavsaga giremeyen araclar da dahildir. PPO bu trafikleri egitimde gormedi.

## Bekci kapali

| Yontem | Ort. bekleme (sn) | En dusuk-en yuksek | MP (duranlar)'dan iyi oldugu trafik | En uzun kirmizi (sn) | En uzun bekleyen arac (sn) |
|---|---|---|---|---|---|
| Sabit 15/15 sn | 23.4 | 8.1-48.0 | 0/10 | 19 | 286 |
| Sabit 20/15 sn | 28.0 | 10.0-52.7 | 0/10 | 24 | 365 |
| Max Pressure (butun araclar) | 15.2 | 7.4-25.8 | 1/10 | 359 | 437 |
| Max Pressure (duranlar) | 13.2 | 7.2-17.7 |  | 189 | 321 |
| Yapay zeka (PPO) | 11.2 | 6.8-14.9 | 10/10 | 199 | 364 |

## Bekci acik

| Yontem | Ort. bekleme (sn) | En dusuk-en yuksek | MP (duranlar)'dan iyi oldugu trafik | En uzun kirmizi (sn) | En uzun bekleyen arac (sn) |
|---|---|---|---|---|---|
| Sabit 15/15 sn | 23.4 | 8.1-48.0 | 0/10 | 19 | 286 |
| Sabit 20/15 sn | 28.0 | 10.0-52.7 | 0/10 | 24 | 365 |
| Max Pressure (butun araclar) | 14.6 | 7.4-20.0 | 2/10 | 114 | 384 |
| Max Pressure (duranlar) | 13.3 | 7.3-17.8 |  | 114 | 353 |
| Yapay zeka (PPO) | 11.2 | 6.6-14.7 | 10/10 | 114 | 331 |
