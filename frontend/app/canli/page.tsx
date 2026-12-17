"use client";

import KavsakCizimi from "@/components/KavsakCizimi";
import { type Faz, SIMULASYON_SURESI_SN } from "@/lib/canli";
import { sayi } from "@/lib/bicim";
import { useCanliKavsak } from "@/lib/useCanliKavsak";

const SERIT_ADI: Record<string, string> = {
  bati_0: "Batı, sağ şerit",
  bati_1: "Batı, sol şerit",
  dogu_0: "Doğu, sağ şerit",
  dogu_1: "Doğu, sol şerit",
  kuzey_0: "Kuzey",
  guney_0: "Güney",
};

const FAZ_ADI: Record<Faz, string> = {
  kuzey_guney_yesil: "Kuzey–Güney yeşil",
  dogu_bati_yesil: "Doğu–Batı yeşil",
  sari: "Sarı (geçiş)",
  kirmizi: "Hepsi kırmızı",
};

const saat = (sn: number) => `${String(Math.floor(sn / 60)).padStart(2, "0")}:${String(sn % 60).padStart(2, "0")}`;

export default function CanliKavsakSayfasi() {
  const { mesaj, sonYesil, durum, backendTanimli, sonrakiDeneme } = useCanliKavsak(1);
  const yedek = mesaj?.kaynak === "sabit_yedek";

  const toplamKuyruk = mesaj?.seritler.reduce((a, s) => a + s.kuyruk_arac, 0) ?? 0;
  const cizimOzeti = mesaj
    ? `Kavşak kuşbakışı. ${FAZ_ADI[mesaj.aktif_faz]}. Kuyrukta toplam ${toplamKuyruk} araç.`
    : "";

  return (
    <>
      {yedek && (
        <div className="yedek-bandi" role="alert">
          <strong>Fail-safe devrede.</strong> Yapay zekâ devre dışı; ışıklar sabit süreli programla çalışıyor.
        </div>
      )}

      <p className="ust-bilgi">Diyarbakır - prototip kavşak</p>
      <h1>Canlı kavşak</h1>
      <p className="giris">
        Işıkların o anki durumu ve her giriş şeridinde bekleyen araçlar. Veri 10 saniyede bir yenilenir.
      </p>

      {durum === "ornek" && (
        <div className="not" role="status">
          <p>
            {backendTanimli
              ? `Backend'e bağlanılamadı${sonrakiDeneme ? `, ${sonrakiDeneme} sn sonra yeniden denenecek` : ""}. `
              : "Panel henüz backend'in canlı ucuna bağlı değil. "}
            Aşağıda örnek bir akış oynuyor: sayılar gerçek simülasyon değil, 10 saniyelik adımlar 2 saniyede bir gösteriliyor.
          </p>
        </div>
      )}

      {!mesaj ? (
        <p className="yukleniyor" role="status">Bağlanıyor…</p>
      ) : (
        <div className="canli-duzen">
          <figure className="canli-cizim">
            <KavsakCizimi mesaj={mesaj} sonYesil={sonYesil} ozet={cizimOzeti} />
            <figcaption>Her dikdörtgen kuyrukta bekleyen bir araç. Köşelerdeki ışıklar o kolun sinyali.</figcaption>
          </figure>

          <div className="canli-yan">
            <dl className="durum-listesi">
              <div>
                <dt>Işık</dt>
                <dd>{FAZ_ADI[mesaj.aktif_faz]}</dd>
              </div>
              <div>
                <dt>Kontrol</dt>
                <dd className={yedek ? "kontrol-yedek" : undefined}>{yedek ? "Sabit program (yedek)" : "Yapay zekâ"}</dd>
              </div>
              <div>
                <dt>Simülasyon saati</dt>
                <dd>
                  {saat(mesaj.zaman_sn)} <span className="soluk">/ {saat(SIMULASYON_SURESI_SN)}</span>
                </dd>
              </div>
              <div>
                <dt>Veri</dt>
                <dd>{durum === "canli" ? "Canlı (backend)" : "Örnek akış"}</dd>
              </div>
            </dl>

            <table className="sonuc serit-tablosu">
              <caption>Giriş şeritleri</caption>
              <thead>
                <tr>
                  <th scope="col">Şerit</th>
                  <th scope="col">Kuyruk</th>
                  <th scope="col">Bekleme</th>
                </tr>
              </thead>
              <tbody>
                {mesaj.seritler.map((s) => (
                  <tr key={s.id}>
                    <th scope="row">{SERIT_ADI[s.id] ?? s.id}</th>
                    <td>{s.kuyruk_arac} araç</td>
                    <td>{sayi(s.bekleme_sn)} sn</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
