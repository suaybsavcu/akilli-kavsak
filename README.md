<div align="center">

# 🚦 Akıllı Kavşak — Diyarbakır

**Kuyruğa bakan, kararını denetleten, sonucu ekranda gösteren trafik ışığı.**

[![backend](https://github.com/suaybsavcu/akilli-kavsak/actions/workflows/backend.yml/badge.svg)](https://github.com/suaybsavcu/akilli-kavsak/actions/workflows/backend.yml)
[![frontend](https://github.com/suaybsavcu/akilli-kavsak/actions/workflows/frontend.yml/badge.svg)](https://github.com/suaybsavcu/akilli-kavsak/actions/workflows/frontend.yml)
[![codeql](https://github.com/suaybsavcu/akilli-kavsak/actions/workflows/codeql.yml/badge.svg)](https://github.com/suaybsavcu/akilli-kavsak/actions/workflows/codeql.yml)

[Tanıtım sitesi](https://suaybsavcu.github.io/akilli-kavsak/) · [Sonuçlar](#sonuçlar) · [Panel](#panel) · [Kurulum](#kurulum) · [Hangi dosya ne işe yarar?](#hangi-dosya-ne-işe-yarar)

<img src="docs/gorseller/sabit-vs-max-pressure.gif" width="900" alt="Aynı trafikte iki kavşak: solda sabit süreli ışıkta uzun kuyruklar, sağda Max Pressure ile kısa kuyruklar">

<sub>SUMO simülasyonundan kayıt. İki kavşağa aynı araçlar geliyor; 10:00 ile 11:30 arası, yaklaşık 8 kat hızlı.</sub>

</div>

Bu proje, trafik ışığının süresini o anki trafiğe göre ayarlar. Hedef, Diyarbakır'daki ışıklı kavşaklarda bekleme süresini azaltmak. Bir **Happy Hacking Space** topluluk projesidir.

- **Işığı kim yönetiyor?** Canlı akışta **Max Pressure**. Yapay zekâ değil, klasik bir yöntem: kuyruğu uzun olan yöne yeşil yakar.
- **Yapay zekâ nerede?** İki model eğittik, DQN ve PPO. İkisi de depoda deney olarak duruyor; dört hazır senaryoda Max Pressure'ı geçemedikleri için ışığı onlar yönetmiyor.
- **Karar yanlışsa?** Her karar ışığa gitmeden önce bir **bekçiden** geçer. Sorun olursa sistem sabit süreli programa döner.

> **EN:** Adaptive traffic signal control for a Diyarbakır intersection, simulated in SUMO. The live signal is driven by Max Pressure (a classic queue-based method) behind a fail-safe guard; the DQN and PPO agents are kept as experiments. Results are from simulation only, not from the field. A Happy Hacking Space community project.

---

## Sonuçlar

![Altı trafik türünde dört yöntemin ortalama bekleme süresi. Değerler aşağıdaki tabloda.](docs/gorseller/bekleme-grafigi.png)

<details>
<summary><b>Aynı sayılar tablo olarak</b></summary>

Araç başına ortalama bekleme, saniye. Her hücre 10 denemenin ortalaması.

| Yöntem | Dalgalı | Sürekli | Varsayılan | Sabah pik | Akşam pik | Gece |
|---|---|---|---|---|---|---|
| Kör 15 sn | 26.4 | 108.7 | **7.6** | 108.1 | 89.4 | 3.8 |
| **Max Pressure (canlıda)** | 14.7 | 90.7 | **7.6** | **96.2** | **80.1** | **2.8** |
| Yapay zekâ (DQN) | 21.2 | 122.9 | 32.7 | 146.0 | 142.8 | 13.1 |
| Yapay zekâ (PPO) | **11.6** | **87.2** | 8.0 | 106.3 | 87.9 | 3.6 |

Kaynak: [ai/results/bekcili_kiyas.md](ai/results/bekcili_kiyas.md)

</details>

**Bu sonuç nasıl okunmalı?**

- **Max Pressure** dört hazır senaryonun üçünde en az bekleten yöntem. Varsayılan trafikte "kör 15 sn" ile başa baş. Kör 15 sn, trafiğe hiç bakmadan 15 saniyede bir yön değiştiren programdır.
- **PPO** yalnızca üretilmiş trafiklerde (dalgalı ve sürekli) önde. Bu yüzden deney olarak kaldı.
- **DQN**, ilk modelimiz. SUMO'nun varsayılan sabit programına (42 sn yeşil) göre beklemeyi 77.2 sn'den 23.9 sn'ye indirdi (−%69.1), ama iyi ayarlanmış kısa döngülü programı geçemedi. Bu ölçümde bekçi ve all-red yoktu, o yüzden yukarıdaki tabloyla doğrudan kıyaslanamaz. Ayrıntı: [kiyas_tablosu.md](ai/results/kiyas_tablosu.md)
- Yolda kalan ve kuyruk yüzünden kavşağa giremeyen araçlar da hesaba dahildir.

---

## Panel

Panel üç sayfadan oluşur, Türkçe ve İngilizce çalışır.

### Canlı kavşak

Hangi yönün yeşil olduğunu ve her şeritte kaç aracın beklediğini gösterir.

<img src="docs/gorseller/panel-canli.png" width="850" alt="Canlı kavşak sayfası: kuşbakışı kavşak çizimi, yanında ışık durumu, kontrol yöntemi ve şerit kuyrukları">

### Kıyas

Aynı trafiği sabit süreli ışıkla ve Max Pressure ile yan yana koyar. Üstteki sekmelerden senaryo seçilir. Buradaki sayılar tek denemedir, bu yüzden 10 denemelik tablodan biraz farklıdır.

<img src="docs/gorseller/panel-kiyas.png" width="850" alt="Kıyas sayfası: bekleme, yolculuk süresi ve geçen araç için tablo ve grafikler">

### Senaryo çalıştırma

Bir trafik seçilir, API anahtarı girilir ve simülasyon başlar. Bitince sonuç kıyas sayfasında açılır.

<img src="docs/gorseller/panel-senaryo.png" width="850" alt="Senaryo sayfası: dört trafik seçeneği ve API anahtarı alanı">

### Telefonda

<p>
  <img src="docs/gorseller/mobil-kiyas.png" width="270" alt="Telefonda kıyas sayfası">
  <img src="docs/gorseller/mobil-canli.png" width="270" alt="Telefonda canlı kavşak sayfası">
  <img src="docs/gorseller/mobil-senaryo.png" width="270" alt="Telefonda senaryo sayfası">
</p>

---

## Nasıl çalışır?

```mermaid
flowchart LR
    S["SUMO<br>simüle trafik"] -->|şerit kuyrukları| M["Max Pressure<br>5 sn'de bir karar"]
    M -->|önerilen faz| B{"Bekçi<br>kurallara uygun mu?"}
    B -->|evet| I["Işık"]
    B -->|hayır| Y["Sabit program<br>(yedek)"] --> I
    I --> S
    I -->|canlı durum| P["Backend ve<br>web paneli"]
```

1. **Dijital ikiz:** Kavşak [SUMO](https://eclipse.dev/sumo/) trafik simülatöründe kurulur. İki yönlü ana bulvar (2 şerit) ve iki yan yol (1 şerit) var. Varsayılan trafikte saatte yaklaşık 2240 araç gelir.
2. **Karar:** Max Pressure her 5 saniyede bir yönlerin kuyruğunu sayar ve hangisine yeşil yakılacağını önerir.
3. **Denetim:** Bekçi öneriyi kurallarla karşılaştırır, uygun değilse uygulamaz.
4. **Yayın:** Backend sonucu panele canlı gönderir.

### Bekçi devreye girince

Yeşil en az 10 sn, sarı 3 sn yanar ve hiçbir yön 120 sn'den uzun kırmızıda bırakılmaz. Geçersiz ya da geciken bir kararda ışık sabit programa döner, panelde kırmızı bant çıkar. Kuralların tamamı: [security/FAIL_SAFE.md](security/FAIL_SAFE.md)

<img src="docs/gorseller/panel-fail-safe.png" width="850" alt="Üstte kırmızı 'Fail-safe devrede' bandı olan canlı kavşak sayfası">

<sub>Bu görüntü, backend kapalıyken panelin oynattığı örnek akıştan alındı. Sarı not bunu söylüyor.</sub>

---

## Kurulum

### Paneli ve API'yi aç (Docker)

```bash
cp backend/.env.example backend/.env    # API_KEYS ve FRONTEND_ORIGIN=http://localhost:3000 doldur
docker compose up --build
```

Panel http://localhost:3000, API belgesi http://localhost:8000/docs adresinde açılır. Docker imajında SUMO yoktur; canlı sayfa örnek akışı gösterir, başlatılan simülasyonlar örnek sonuç döner. Gerçek simülasyon için [backend/README.md](backend/README.md#yerel-dockersız) içindeki yerel kurulumu kullan.

<img src="docs/gorseller/api-uclari.png" width="850" alt="API belgesi sayfası: health, kavsaklar, ozet ve simulasyonlar uçları">

### Simülasyonu çalıştır

Python 3.12+ ve [SUMO](https://sumo.dlr.de/docs/Downloads.php) gerekir, `SUMO_HOME` ortam değişkeni tanımlı olmalı.

```bash
cd ai
pip install -r requirements.txt

python src/servis.py          # canlı akışı dene: ilk 3 mesajı yazar
python src/bekcili_kiyas.py   # yukarıdaki tabloyu yeniden üret (birkaç dakika)
python src/train.py           # DQN modelini baştan eğit (yaklaşık 20-70 dk)
```

Trafik yoğunluğu `ai/src/sade_kavsak.py` dosyasının başındaki `SENARYOLAR` sözlüğünde, ortak ayarlar `ai/src/ayarlar.py` dosyasındadır.

---

## Hangi dosya ne işe yarar?

```
akilli-kavsak/
├── ai/          Simülasyon, Max Pressure, bekçi, DQN ve PPO deneyleri
├── backend/     API: sonuçları ve canlı durumu sunar (FastAPI)
├── frontend/    Web paneli (Next.js)
├── security/    Fail-safe kuralları, tehdit modeli, KVKK, sunucu kurulumu
├── docs/        Tanıtım sitesi, ekip belgeleri, bu sayfadaki görseller
└── .github/     Otomatik testler ve PR şablonları
```

Ayrıntı için klasörün üstüne tıkla.

<details>
<summary><b>🧠 ai/</b>: simülasyon ve ışık yöntemleri</summary>

| Dosya | Ne işe yarar? |
|---|---|
| **Işığı yöneten kod** | |
| [`src/servis.py`](ai/src/servis.py) | Backend'in çağırdığı kapı: canlı akışı ve kıyas özetini üretir |
| [`src/max_pressure.py`](ai/src/max_pressure.py) | Max Pressure yöntemi |
| [`src/bekci.py`](ai/src/bekci.py) | Bekçi: her kararı ışığa gitmeden önce denetler |
| [`src/all_red.py`](ai/src/all_red.py) | Yön değişirken 3 sn sarı ve 1 sn "her yön kırmızı" uygulayan ortam |
| **Kavşak ve trafik** | |
| [`src/sade_kavsak.py`](ai/src/sade_kavsak.py) | Kavşağın modelini ve dört senaryonun trafiğini kurar |
| [`src/ayarlar.py`](ai/src/ayarlar.py) | Eğitim ve kıyasın ortak ayarları |
| [`src/dalgali_trafik.py`](ai/src/dalgali_trafik.py) | Eğitim ve test için rastgele trafik üretir |
| [`src/osm_araclari/`](ai/src/osm_araclari/) | Gerçek OpenStreetMap haritasıyla çalışma denemeleri |
| **Eğitim ve ölçüm** | |
| [`src/train.py`](ai/src/train.py) | DQN modelini eğitir |
| [`src/ppo_egit.py`](ai/src/ppo_egit.py) | PPO modelini eğitir (deney) |
| [`src/compare.py`](ai/src/compare.py) | DQN'i sabit ışıkla kıyaslar, grafik çizer |
| [`src/kiyas_tablosu.py`](ai/src/kiyas_tablosu.py) | Yedi yöntemi dört senaryoda kıyaslar (bekçisiz) |
| [`src/bekcili_kiyas.py`](ai/src/bekcili_kiyas.py) | Bu sayfadaki ana tabloyu üretir (bekçi açık) |
| **Veri ve çıktılar** | |
| [`data/`](ai/data/) | SUMO ağı (`*.net.xml`), senaryoların trafiği (`*.rou.xml`), kaynak harita (`kavsak.osm`) |
| [`models/`](ai/models/) | Eğitilmiş modeller: `dqn_kavsak.zip` ve `ppo_kavsak.zip` |
| [`results/`](ai/results/) | Kıyas tabloları, grafik ve panelin okuduğu `ozet_*.json` dosyaları |

</details>

<details>
<summary><b>⚙️ backend/</b>: API</summary>

| Dosya | Ne işe yarar? |
|---|---|
| [`main.py`](backend/main.py) | Giriş noktası, bütün uçları bağlar |
| [`routers/health.py`](backend/routers/health.py) | Servis ayakta mı? |
| [`routers/kavsaklar.py`](backend/routers/kavsaklar.py) | Kavşak listesi |
| [`routers/ozet.py`](backend/routers/ozet.py) | Hazır kıyas sonucu |
| [`routers/canli.py`](backend/routers/canli.py) | Canlı durum (WebSocket) |
| [`routers/simulasyonlar.py`](backend/routers/simulasyonlar.py) | Simülasyon başlatma ve durumunu sorma |
| [`canli_yayin.py`](backend/canli_yayin.py) | Tek simülasyonu bütün izleyicilere dağıtır |
| [`calistirici.py`](backend/calistirici.py) | `ai/` koduna köprü: simülasyonu ayrı süreçte çalıştırır |
| [`auth.py`](backend/auth.py) | API anahtarını kontrol eder |
| [`istek_siniri.py`](backend/istek_siniri.py) | Kısa sürede çok istek atanı durdurur |
| [`guvenlik.py`](backend/guvenlik.py) | Yalnızca izinli adreslerin API'ye bağlanmasını sağlar (CORS) |
| [`denetim.py`](backend/denetim.py) | Kim, ne zaman, ne yaptı kaydı |
| [`kavsak_db.py`](backend/kavsak_db.py), [`olcum_db.py`](backend/olcum_db.py) | Kavşakların ve ölçümlerin veritabanı (SQLite) |
| [`tests/`](backend/tests/) | Otomatik testler |
| [`.env.example`](backend/.env.example) | Gizli ayarların şablonu |
| [`requirements.txt`](backend/requirements.txt), [`requirements.lock`](backend/requirements.lock) | Paketler ve Docker'ın kurduğu kilitli sürümler |
| [`Dockerfile`](backend/Dockerfile) | Backend'in Docker imajı |

</details>

<details>
<summary><b>🖥️ frontend/</b>: web paneli</summary>

| Dosya | Ne işe yarar? |
|---|---|
| [`app/canli/`](frontend/app/canli/page.tsx) | Canlı kavşak sayfası |
| [`app/kiyas/`](frontend/app/kiyas/page.tsx) | Kıyas sayfası |
| [`app/senaryo/`](frontend/app/senaryo/page.tsx) | Senaryo çalıştırma sayfası |
| [`app/globals.css`](frontend/app/globals.css) | Renkler, yazı tipi ve düzen |
| [`components/KavsakCizimi.tsx`](frontend/components/KavsakCizimi.tsx) | Kuşbakışı kavşak çizimi |
| [`components/KucukGrafik.tsx`](frontend/components/KucukGrafik.tsx) | Kıyas sayfasındaki küçük grafikler |
| [`components/UstBar.tsx`](frontend/components/UstBar.tsx), [`AltBar.tsx`](frontend/components/AltBar.tsx) | Üst menü ve alt bilgi |
| [`lib/api.ts`](frontend/lib/api.ts), [`lib/simulasyon.ts`](frontend/lib/simulasyon.ts) | Backend'e yapılan istekler |
| [`lib/useCanliKavsak.ts`](frontend/lib/useCanliKavsak.ts), [`lib/canli.ts`](frontend/lib/canli.ts) | Canlı bağlantı ve backend yokken oynatılan örnek akış |
| [`lib/metinler.ts`](frontend/lib/metinler.ts), [`lib/dil.ts`](frontend/lib/dil.ts) | Türkçe ve İngilizce metinler, dil seçimi |
| [`lib/ornekVeri.ts`](frontend/lib/ornekVeri.ts) | Backend kapalıyken gösterilen kayıtlı sonuçlar |
| [`lib/senaryolar.ts`](frontend/lib/senaryolar.ts), [`lib/tipler.ts`](frontend/lib/tipler.ts), [`lib/bicim.ts`](frontend/lib/bicim.ts) | Senaryo adları, veri tipleri, sayı biçimi |

</details>

<details>
<summary><b>🔒 security/</b>: güvenlik</summary>

| Dosya | Ne işe yarar? |
|---|---|
| [`FAIL_SAFE.md`](security/FAIL_SAFE.md) | Bekçinin uyduğu kurallar ve bilinen eksikler |
| [`THREAT_MODEL.md`](security/THREAT_MODEL.md) | Sisteme ne gibi saldırılar olabilir, nasıl önlenir |
| [`KVKK.md`](security/KVKK.md) | Kişisel veriler ve saklama süreleri |
| [`MANUEL_TEST.md`](security/MANUEL_TEST.md) | Elle yapılacak güvenlik testleri |
| [`SUNUCU.md`](security/SUNUCU.md) | Gerçek bir sunucuya HTTPS ile kurulum |

</details>

<details>
<summary><b>📚 docs/ ve kök dosyalar</b></summary>

| Dosya | Ne işe yarar? |
|---|---|
| [`docs/index.html`](docs/index.html) | Tanıtım sitesi (GitHub Pages) |
| [`docs/gorseller/`](docs/gorseller/) | Bu sayfadaki görseller |
| [`docs/ekip/mimari.md`](docs/ekip/mimari.md) | Parçaların nasıl bağlandığı ve API sözleşmesi |
| [`docs/ekip/gorevler.md`](docs/ekip/gorevler.md) | Görev panosu; her kişinin ayrı dosyası da burada |
| [`docs/ekip/git-rehberi.md`](docs/ekip/git-rehberi.md) | Git'e yeni başlayanlar için rehber |
| [`docs/ekip/hhs-tasima.md`](docs/ekip/hhs-tasima.md) | Depoyu Happy Hacking Space hesabına taşıma notları |
| [`docker-compose.yml`](docker-compose.yml) | Backend ve paneli birlikte açar |
| [`docker-compose.sunucu.yml`](docker-compose.sunucu.yml), [`Caddyfile`](Caddyfile) | Sunucuda HTTPS'li kurulum |
| [`.github/workflows/`](.github/workflows/) | Her PR'da çalışan testler ve güvenlik taramaları |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Katkı kuralları |
| [`SECURITY.md`](SECURITY.md) | Güvenlik açığı nasıl bildirilir |

</details>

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

## Sınırlar

- Bütün sonuçlar **simülasyondan**, sahada ölçülmedi.
- Kavşak **sadeleştirilmiş** bir modeldir. Gerçek kavşak OpenStreetMap'te çok parçalı (göbekli) çizildiği için tek ışıklı kavşak olarak doğrudan kurulamadı.
- Trafik sayıları **varsayımdır**. Gerçek sayım verisiyle kalibre edilmesi gerekir.

---

## Yol haritası

- [x] **Faz 1:** Tek kavşak simülasyon prototipi
- [x] **Faz 2:** Klasik yöntemlerle kıyas (Max Pressure, aktüe sinyal), dört trafik senaryosu, API ve web paneli
- [ ] **Faz 3:** Gerçek kavşak geometrisi ve gerçek sayım verisiyle kalibrasyon + güvenlik denetimi
- [ ] **Faz 4:** Kamera görüntüsünden araç sayımı (YOLO) ve arızalı sinyal alarmı
- [ ] **Faz 5:** Belediye ile tek kavşakta pilot çalışma
- [ ] **Faz 6:** Ardışık kavşakların koordinasyonu (yeşil dalga, çok ajanlı öğrenme)

---

## Topluluk

Happy Hacking Space, Diyarbakır · [GitHub](https://github.com/HappyHackingSpace)
