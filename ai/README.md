# ai/ — Yapay zekâ

**Sorumlu:** Şuayb · Görevler: [docs/ekip/suayb.md](../docs/ekip/suayb.md)

SUMO simülasyonu, trafik ışığı ajanları (DQN ve deney olarak PPO), Max Pressure ve (Faz 4'te) kameradan araç sayımı.

```bash
cd ai
pip install -r requirements.txt
python src/sade_kavsak.py   # kavşağı ve trafiği kur
python src/train.py         # ajanı eğit
python src/compare.py       # sabit ışıkla kıyasla
python src/servis.py        # backend arayüzünü dene (özet JSON + canlı akış)
```

| Yol | İçerik |
|---|---|
| `src/sade_kavsak.py` | Kavşak modeli + trafik talebi |
| `src/ayarlar.py` | Eğitim ve kıyas için ortak ayarlar |
| `src/train.py` | DQN eğitimi |
| `src/compare.py` | Sabit ışık vs AI kıyası |
| `src/max_pressure.py` | Canlı akışı yöneten ve `/ozet`te kıyaslanan yöntem: yapay zekâ değil, kuyruğu uzun yöne yeşil yakar |
| `src/all_red.py` | Canlı akışın ve PPO'nun ortamı: 5 sn'de bir karar, 3 sn sarı + 1 sn all-red |
| `src/dalgali_trafik.py` | Eğitim ve test için rastgele trafik üretir |
| `src/ppo_egit.py` | PPO eğitimi (deney; yarıda kalırsa devam eder) |
| `src/bekcili_kiyas.py` | Bekçi açıkken kör 15 sn, Max Pressure, DQN ve PPO kıyası ([sonuç](results/bekcili_kiyas.md)) |
| `src/osm_araclari/` | Gerçek OpenStreetMap haritasıyla çalışma denemeleri |
| `src/servis.py` | Backend'in çağırdığı arayüz: `ozet_hesapla(senaryo)` ve `simulasyon_akisi(senaryo)`, bkz. [mimari.md](../docs/ekip/mimari.md). Özet `results/ozet_<senaryo>.json` dosyasına önbelleğe alınır |
| `data/` | SUMO ağ ve rota dosyaları |
| `models/` | Eğitilmiş model |
| `results/` | Kıyas grafiği ve tablolar |
