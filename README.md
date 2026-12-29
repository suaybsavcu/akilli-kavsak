# Akıllı Kavşak — Diyarbakır

Pekiştirmeli öğrenme (reinforcement learning) ile trafik ışığı süresini anlık trafiğe göre ayarlayan bir yapay zekâ sistemi. Hedef: Diyarbakır'daki sinyalize kavşaklarda bekleme süresini azaltmak.

Bir **Happy Hacking Space** topluluk projesidir.

> **EN:** Reinforcement-learning traffic signal controller (SUMO + DQN) for a Diyarbakır intersection. In simulation it cuts average waiting time per vehicle by ~69% versus SUMO's default fixed-time signal (42 s green), but it does not yet beat a well-tuned short-cycle fixed program. A Happy Hacking Space community project.

🌐 **Tanıtım sitesi:** https://suaybsavcu.github.io/akilli-kavsak/

---

## Sonuç (simülasyon)

| | Sabit süreli ışık (42 sn yeşil) | Yapay zekâ (DQN) | Fark |
|---|---|---|---|
| Araç başı ortalama bekleme | 77.2 sn | **23.9 sn** | **−%69.1** |
| Ortalama yolculuk süresi | 135.8 sn | **76.2 sn** | **−%43.9** |
| 1 saatte kavşaktan geçen araç | 2120 | **2189** | **+69 araç** |

Her iki taraf da **aynı trafikle** (aynı rastgelelik tohumu) çalıştırıldı. Ölçü, SUMO'nun her araç için kaydettiği yolculuk bilgisidir (`tripinfo`). Bir saatin sonunda hâlâ yolda olan ve kuyruk yüzünden kavşağa hiç giremeyen araçlar da hesaba dahildir.

**Bu tablo nasıl okunmalı?**

- **Model, iyi ayarlanmış kısa döngülü sabit programı henüz geçemiyor.** Trafiğe hiç bakmadan her 15 saniyede bir yön değiştiren program ("kör 15 sn") dört senaryonun dördünde de daha az bekletiyor:

  | Ortalama bekleme (3 denemenin ortalaması) | Varsayılan | Sabah pik | Akşam pik | Gece |
  |---|---|---|---|---|
  | Kör 15 sn | **6.5 sn** | **38.3 sn** | **32.8 sn** | **3.4 sn** |
  | Yapay zekâ (DQN) | 24.2 sn | 97.5 sn | 82.8 sn | 12.5 sn |

  Bütün yöntemler: [ai/results/kiyas_tablosu.md](ai/results/kiyas_tablosu.md)
- **Fark, eskiden burada yazandan büyük; sebebi modelin iyileşmesi değil, ölçümün düzelmesidir.** Model aynı model. Eski ölçüm yalnızca yolculuğunu bitiren araçları sayıyor, sabit ışıkta mahsur kalanları görmüyordu ([#58](https://github.com/suaybsavcu/akilli-kavsak/pull/58)). Eski ve yeni sayılar birbiriyle kıyaslanamaz.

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

**Gereksinimler:** Python 3.12+ ve [SUMO](https://sumo.dlr.de/docs/Downloads.php). Windows'ta `.msi` kurulumu yeterli. `SUMO_HOME` ortam değişkeni tanımlı olmalı.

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
- Sonuç tablosundaki sabit program SUMO'nun varsayılanıdır (yönlere eşit süre, 42 sn yeşil). İyi ayarlanmış kısa döngülü sabit program (kör 15 sn) modelden daha iyi sonuç veriyor; model onu henüz geçemedi.

---

## Yol haritası

- [x] **Faz 1:** Tek kavşak simülasyon prototipi (DQN, 42 sn'lik sabit programa göre −%69.1 bekleme)
- [ ] **Faz 2:** Klasik akıllı yöntemlerle kıyas (Max Pressure, aktüe sinyal), farklı trafik senaryoları (sabah/akşam pik, gece) + API ve web paneli
- [ ] **Faz 3:** Gerçek kavşak geometrisi ve gerçek sayım verisiyle kalibrasyon + güvenlik denetimi
- [ ] **Faz 4:** Kamera görüntüsünden araç sayımı (YOLO) ve arızalı sinyal alarmı
- [ ] **Faz 5:** Belediye ile tek kavşakta pilot çalışma
- [ ] **Faz 6:** Ardışık kavşakların koordinasyonu (yeşil dalga, çok ajanlı öğrenme)

Fazların kişilere dağılımı: [docs/ekip/gorevler.md](docs/ekip/gorevler.md)

---

## Topluluk

Happy Hacking Space, Diyarbakır · [GitHub](https://github.com/HappyHackingSpace)
