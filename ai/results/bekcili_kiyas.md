# Bekci acikken kiyas

Ureten: `ai/src/bekcili_kiyas.py`. Ortalama bekleme (sn), her hucre 10 deneme. Parantez: Max Pressure (duranlar)'dan iyi oldugu deneme sayisi. Butun yontemlerde bekci acik, 3 sn sari ve 1 sn all-red var; DQN 10 sn'de, digerleri 5 sn'de bir karar verir. Yolda kalan ve kavsaga giremeyen araclar da dahildir.

`dalgali`: yogunluk 5 dakikada bir degisir. `surekli`: yogunluk bir saat ayni kalir. Ikisi de uretilmis trafiktir; PPO bu dosyalari ve dort hazir senaryoyu egitimde gormedi.

| Yontem | dalgali | surekli | varsayilan | sabah_pik | aksam_pik | gece | En uzun kirmizi (sn) |
|---|---|---|---|---|---|---|---|
| Kor 15 sn | 26.4 (1/10) | 108.7 (1/10) | 7.6 (6/10) | 108.1 (2/10) | 89.4 (2/10) | 3.8 (0/10) | 19 |
| Max Pressure (duranlar) | 14.7 | 90.7 | 7.6 | 96.2 | 80.1 | 2.8 | 114 |
| Yapay zeka (DQN) | 21.2 (0/10) | 122.9 (1/10) | 32.7 (0/10) | 146.0 (0/10) | 142.8 (0/10) | 13.1 (0/10) | 114 |
| Yapay zeka (PPO) | 11.6 (10/10) | 87.2 (7/10) | 8.0 (2/10) | 106.3 (2/10) | 87.9 (2/10) | 3.6 (0/10) | 114 |
