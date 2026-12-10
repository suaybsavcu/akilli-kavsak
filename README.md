# Akıllı Kavşak — Diyarbakır

Pekiştirmeli öğrenme (reinforcement learning) ile trafik ışığı süresini anlık trafiğe göre ayarlayan bir yapay zekâ prototipi. Hedef: Diyarbakır'daki sinyalize kavşaklarda bekleme süresini azaltmak.

> **EN:** Reinforcement-learning traffic signal controller (SUMO + DQN) for a Diyarbakır intersection. In simulation it cuts average waiting time per vehicle by ~57% versus a fixed-time signal.

🌐 **Tanıtım sitesi:** https://suaybsavcu.github.io/akilli-kavsak/

---

## Sonuç (simülasyon)

| | Sabit süreli ışık | Yapay zekâ (DQN) | Fark |
|---|---|---|---|
| Araç başı ortalama bekleme | 52.1 sn | **22.5 sn** | **−%56.8** |
| Ortalama yolculuk süresi | 106.6 sn | **74.8 sn** | **−%29.8** |
| 1 saatte kavşaktan geçen araç | 2120 | **2189** | **+69 araç** |

Her iki taraf da **aynı trafikle** (aynı rastgelelik tohumu) çalıştırıldı. Ölçü, SUMO'nun her araç için kaydettiği yolculuk bilgisidir (`tripinfo`).

![Kıyaslama](results/karsilastirma.png)

---

## Nasıl çalışır?

1. **Dijital ikiz:** Kavşak, [SUMO](https://eclipse.dev/sumo/) trafik simülatöründe kurulur. İki yönlü ana bulvar (2 şerit) ve iki yan yol (1 şerit), saatte yaklaşık 2240 araç.
2. **Öğrenme:** Bir DQN ajanı ([sumo-rl](https://github.com/LucasAlegre/sumo-rl) + [stable-baselines3](https://github.com/DLR-RM/stable-baselines3)) her 10 saniyede bir hangi yöne yeşil yakacağına karar verir. Ödülü, araçların toplam bekleme süresindeki azalmadır.
3. **Gerçekçi kısıtlar:** En az 10 sn yeşil ve 3 sn sarı. Ajan ışığı anlamsız hızda değiştiremez.
4. **Kıyas:** Eğitilen ajan, aynı trafikte sabit süreli programla yarıştırılır.

---

## Kurulum ve çalıştırma

**Gereksinimler:** Python 3.10+ ve [SUMO](https://sumo.dlr.de/docs/Downloads.php). Windows'ta `.msi` kurulumu yeterli. `SUMO_HOME` ortam değişkeni tanımlı olmalı.

```bash
pip install -r requirements.txt

python src/sade_kavsak.py   # 1) kavşağı ve trafiği kur
python src/train.py         # 2) ajanı eğit (~20-70 dk, bilgisayara göre)
python src/compare.py       # 3) sabit ışıkla kıyasla + grafik
```

> **Not:** Komutları her zaman **projenin kök klasöründen** çalıştır. Betikler `data/`, `models/` ve `results/` klasörlerine göreli yolla eriştiği için `src/` içinden çalıştırılırsa dosyaları bulamaz.

Trafik yoğunluğunu değiştirmek için `src/sade_kavsak.py` dosyasının başındaki `TALEP` sözlüğünü düzenle. Eğitim ve kıyas ayarları `src/ayarlar.py` dosyasında.

---

## Proje yapısı

```
src/
  sade_kavsak.py    kavşak modeli + trafik talebi
  ayarlar.py        eğitim ve kıyas için ortak ayarlar
  train.py          DQN eğitimi
  compare.py        sabit ışık vs yapay zekâ kıyası
  osm_araclari/     gerçek OpenStreetMap haritasıyla çalışma denemeleri
data/               SUMO ağ ve rota dosyaları, kaynak OSM haritası
models/             eğitilmiş model (dqn_kavsak.zip)
results/            kıyas grafiği
docs/               tanıtım sitesi (GitHub Pages)
```

---

## Sınırlar (dürüst notlar)

- Bu bir **simülasyon** sonucudur, sahada ölçülmemiştir.
- Kavşak **sadeleştirilmiş** bir modeldir. Gerçek kavşak OpenStreetMap'te çok parçalı (göbekli) çizildiği için tek ışıklı kavşak olarak doğrudan kurulamadı.
- Trafik sayıları **varsayımdır**. Gerçek sayım verisiyle kalibre edilmesi gerekir.
- Karşılaştırılan sabit program SUMO'nun varsayılanıdır (yönlere eşit süre). İyi ayarlanmış bir sahadaki programa karşı fark daha küçük olabilir.

---

## Yol haritası

- [x] **Faz 1:** Tek kavşak simülasyon prototipi (DQN, −%56.8 bekleme)
- [ ] **Faz 2:** Klasik akıllı yöntemlerle kıyas (Max Pressure, aktüe sinyal) ve farklı trafik senaryoları (sabah/akşam pik, gece)
- [ ] **Faz 3:** Gerçek kavşak geometrisi ve gerçek sayım verisiyle kalibrasyon
- [ ] **Faz 4:** Kamera görüntüsünden araç sayımı (YOLO) ve arızalı sinyal alarmı
- [ ] **Faz 5:** Belediye ile tek kavşakta pilot çalışma
- [ ] **Faz 6:** Ardışık kavşakların koordinasyonu (yeşil dalga, çok ajanlı öğrenme)

---

## Geliştirici

**Şuayb Savcu**, AI Developer, Diyarbakır · [GitHub](https://github.com/suaybsavcu)
