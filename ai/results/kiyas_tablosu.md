# Kiyas tablosu

Ureten: `ai/src/kiyas_tablosu.py`. Her hucre 3 denemenin ortalamasi, parantezde en dusuk ve en yuksek deger.

## Ortalama bekleme (sn, dusuk olan iyi)

| Yontem | varsayilan | sabah_pik | aksam_pik | gece |
|---|---|---|---|---|
| Sabit isik | 51.7 (51.3-52.1) | 65.2 (64.0-67.3) | 65.1 (64.9-65.4) | 13.9 (13.8-14.1) |
| Sensorlu (aktue) | 21.3 (18.4-26.9) | 66.6 (65.1-69.4) | 72.4 (71.9-73.3) | 2.7 (2.6-2.8) |
| Max Pressure | 33.4 (31.6-35.6) | 47.2 (35.4-53.1) | 40.2 (33.7-45.2) | 1.4 (1.4-1.4) |
| Max Pressure (duranlar) | 26.9 (23.9-30.3) | 51.4 (45.8-56.4) | 48.8 (46.8-50.8) | 3.8 (3.6-4.3) |
| Yapay zeka (DQN) | 22.9 (22.4-23.7) | 37.1 (33.0-42.1) | 34.6 (32.2-38.8) | 12.3 (11.9-12.7) |

## Kavsaktan gecen arac (yuksek olan iyi)

| Yontem | varsayilan | sabah_pik | aksam_pik | gece |
|---|---|---|---|---|
| Sabit isik | 2118 | 2388 | 2373 | 614 |
| Sensorlu (aktue) | 2188 | 2456 | 2436 | 616 |
| Max Pressure | 2174 | 2478 | 2507 | 618 |
| Max Pressure (duranlar) | 2189 | 2464 | 2465 | 617 |
| Yapay zeka (DQN) | 2188 | 2461 | 2488 | 615 |
