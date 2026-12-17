# Akıllı Kavşak — Diyarbakır

Pekiştirmeli öğrenme (reinforcement learning) ile trafik ışığı süresini anlık trafiğe göre ayarlayan bir yapay zekâ sistemi. Hedef: Diyarbakır'daki sinyalize kavşaklarda bekleme süresini azaltmak.

Bir **Happy Hacking Space** topluluk projesidir.

> **EN:** Reinforcement-learning traffic signal controller (SUMO + DQN) for a Diyarbakır intersection. In simulation it cuts average waiting time per vehicle by ~57% versus a fixed-time signal. A Happy Hacking Space community project.

🌐 **Tanıtım sitesi:** https://suaybsavcu.github.io/akilli-kavsak/

---

## Sonuç (simülasyon)

| | Sabit süreli ışık | Yapay zekâ (DQN) | Fark |
|---|---|---|---|
| Araç başı ortalama bekleme | 52.1 sn | **22.5 sn** | **−%56.8** |
| Ortalama yolculuk süresi | 106.6 sn | **74.8 sn** | **−%29.8** |
| 1 saatte kavşaktan geçen araç | 2120 | **2189** | **+69 araç** |

Her iki taraf da **aynı trafikle** (aynı rastgelelik tohumu) çalıştırıldı. Ölçü, SUMO'nun her araç için kaydettiği yolculuk bilgisidir (`tripinfo`).

![Kıyaslama](ai/results/karsilastirma.png)

---

## Ekip

| Kişi | Rol | Klasör | Görev dosyası |
|---|---|---|---|
| **Şuayb Savcu** | AI Developer · proje sorumlusu | [`ai/`](ai/) | [docs/ekip/suayb.md](docs/ekip/suayb.md) |
| **Yakup** | Backend (okuma tarafı) | [`backend/`](backend/) | [docs/ekip/yakup.md](docs/ekip/yakup.md) |
| **Atacan** | Frontend · Backend (küçük parça) | [`frontend/`](frontend/) · [`backend/`](backend/) | [docs/ekip/atacan.md](docs/ekip/atacan.md) |
| **Rumet** | Backend (yazma + koruma) · Siber güvenlik | [`backend/`](backend/) · [`security/`](security/) | [docs/ekip/rumet.md](docs/ekip/rumet.md) |

Ortak görev panosu: [docs/ekip/gorevler.md](docs/ekip/gorevler.md) · Mimari ve API sözleşmesi: [docs/ekip/mimari.md](docs/ekip/mimari.md) · Katkı kuralları: [CONTRIBUTING.md](CONTRIBUTING.md) · **Git rehberi:** [docs/ekip/git-rehberi.md](docs/ekip/git-rehberi.md)

---

## Repo yapısı

```
akilli-kavsak/
├── ai/              Yapay zekâ: SUMO simülasyonu, DQN ajanı, (ileride) YOLO araç sayımı
│   ├── src/         kod
│   ├── data/        SUMO ağ ve rota dosyaları, kaynak OSM haritası
│   ├── models/      eğitilmiş model (dqn_kavsak.zip)
│   └── results/     kıyas grafiği
├── backend/         API: AI sonuçlarını ve canlı kavşak durumunu sunar (FastAPI)
├── frontend/        Web paneli: canlı kavşak, kıyas grafikleri, senaryo çalıştırma
├── security/        Tehdit modeli, güvenlik kontrolleri, fail-safe kuralları
├── docs/            Tanıtım sitesi (GitHub Pages) + ekip dokümanları (docs/ekip/)
└── .github/         Kod sahipleri, issue ve PR şablonları
```

---

## Nasıl çalışır?

1. **Dijital ikiz:** Kavşak, [SUMO](https://eclipse.dev/sumo/) trafik simülatöründe kurulur. İki yönlü ana bulvar (2 şerit) ve iki yan yol (1 şerit), saatte yaklaşık 2240 araç.
2. **Öğrenme:** Bir DQN ajanı ([sumo-rl](https://github.com/LucasAlegre/sumo-rl) + [stable-baselines3](https://github.com/DLR-RM/stable-baselines3)) her 10 saniyede bir hangi yöne yeşil yakacağına karar verir. Ödülü, araçların toplam bekleme süresindeki azalmadır.
3. **Gerçekçi kısıtlar:** En az 10 sn yeşil ve 3 sn sarı. Ajan ışığı anlamsız hızda değiştiremez.
4. **Kıyas:** Eğitilen ajan, aynı trafikte sabit süreli programla yarıştırılır.

---

## Kurulum ve çalıştırma (AI kısmı)

**Gereksinimler:** Python 3.10+ ve [SUMO](https://sumo.dlr.de/docs/Downloads.php). Windows'ta `.msi` kurulumu yeterli. `SUMO_HOME` ortam değişkeni tanımlı olmalı.

```bash
cd ai
pip install -r requirements.txt

python src/sade_kavsak.py   # 1) kavşağı ve trafiği kur
python src/train.py         # 2) ajanı eğit (~20-70 dk, bilgisayara göre)
python src/compare.py       # 3) sabit ışıkla kıyasla + grafik
```

Komutlar `ai/` klasörünün içinden çalıştırılır. Trafik yoğunluğunu değiştirmek için `ai/src/sade_kavsak.py` dosyasının başındaki `TALEP` sözlüğünü düzenle. Eğitim ve kıyas ayarları `ai/src/ayarlar.py` dosyasında.

Backend ve frontend kurulumu kendi klasörlerindeki README dosyalarında. İkisini birlikte Docker ile çalıştırmak için: `cp backend/.env.example backend/.env` → değerleri doldur → `docker compose up --build` (ayrıntı: [backend/README.md](backend/README.md#çalıştırma)).

---

## Sınırlar (dürüst notlar)

- Bu bir **simülasyon** sonucudur, sahada ölçülmemiştir.
- Kavşak **sadeleştirilmiş** bir modeldir. Gerçek kavşak OpenStreetMap'te çok parçalı (göbekli) çizildiği için tek ışıklı kavşak olarak doğrudan kurulamadı.
- Trafik sayıları **varsayımdır**. Gerçek sayım verisiyle kalibre edilmesi gerekir.
- Karşılaştırılan sabit program SUMO'nun varsayılanıdır (yönlere eşit süre). İyi ayarlanmış bir sahadaki programa karşı fark daha küçük olabilir.

---

## Yol haritası

- [x] **Faz 1:** Tek kavşak simülasyon prototipi (DQN, −%56.8 bekleme)
- [ ] **Faz 2:** Klasik akıllı yöntemlerle kıyas (Max Pressure, aktüe sinyal), farklı trafik senaryoları (sabah/akşam pik, gece) + API ve web paneli
- [ ] **Faz 3:** Gerçek kavşak geometrisi ve gerçek sayım verisiyle kalibrasyon + güvenlik denetimi
- [ ] **Faz 4:** Kamera görüntüsünden araç sayımı (YOLO) ve arızalı sinyal alarmı
- [ ] **Faz 5:** Belediye ile tek kavşakta pilot çalışma
- [ ] **Faz 6:** Ardışık kavşakların koordinasyonu (yeşil dalga, çok ajanlı öğrenme)

Fazların kişilere dağılımı: [docs/ekip/gorevler.md](docs/ekip/gorevler.md)

---

## Topluluk

Happy Hacking Space, Diyarbakır · [GitHub](https://github.com/HappyHackingSpace)
