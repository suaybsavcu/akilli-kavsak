# Kiyas tablosu

Ureten: `ai/src/kiyas_tablosu.py`. Her hucre 3 denemenin ortalamasi, parantezde en dusuk ve en yuksek deger. Yolda kalan ve kavsaga giremeyen araclar da dahildir.

## Ortalama bekleme (sn, dusuk olan iyi)

| Yontem | varsayilan | sabah_pik | aksam_pik | gece |
|---|---|---|---|---|
| Sabit 42 sn | 78.8 (77.2-80.8) | 170.0 (160.7-181.2) | 179.3 (174.9-182.1) | 14.2 (14.1-14.4) |
| Kor 20 sn | 23.3 (23.2-23.4) | 76.3 (60.0-86.8) | 80.1 (59.7-107.3) | 4.2 (3.8-4.4) |
| Kor 15 sn | 6.5 (6.4-6.6) | 38.3 (37.3-39.9) | 32.8 (30.5-37.0) | 3.4 (3.3-3.5) |
| Sensorlu (aktue) | 22.8 (19.9-27.8) | 116.4 (111.3-126.0) | 124.7 (120.5-130.3) | 2.9 (2.8-3.1) |
| Max Pressure | 34.9 (33.2-37.3) | 101.9 (67.4-126.1) | 78.8 (52.5-101.1) | 1.6 (1.6-1.6) |
| Max Pressure (5 sn karar) | 10.6 (6.2-17.5) | 65.2 (52.7-85.2) | 57.9 (33.7-86.2) | 2.0 (1.8-2.2) |
| Yapay zeka (DQN) | 24.2 (23.8-25.1) | 97.5 (72.5-122.5) | 82.8 (74.2-94.4) | 12.5 (12.1-12.8) |

## Kavsaktan gecen arac (yuksek olan iyi)

| Yontem | varsayilan | sabah_pik | aksam_pik | gece |
|---|---|---|---|---|
| Sabit 42 sn | 2118 | 2388 | 2373 | 614 |
| Kor 20 sn | 2187 | 2496 | 2496 | 618 |
| Kor 15 sn | 2215 | 2555 | 2573 | 617 |
| Sensorlu (aktue) | 2188 | 2456 | 2436 | 616 |
| Max Pressure | 2174 | 2478 | 2507 | 618 |
| Max Pressure (5 sn karar) | 2203 | 2509 | 2541 | 618 |
| Yapay zeka (DQN) | 2188 | 2461 | 2488 | 615 |
