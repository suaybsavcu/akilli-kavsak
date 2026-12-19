"use client";

import KavsakCizimi from "@/components/KavsakCizimi";
import { SIMULASYON_SURESI_SN } from "@/lib/canli";
import { sayi } from "@/lib/bicim";
import { useCanliKavsak } from "@/lib/useCanliKavsak";
import { useDil } from "@/lib/dil";

const saat = (sn: number) => `${String(Math.floor(sn / 60)).padStart(2, "0")}:${String(sn % 60).padStart(2, "0")}`;

export default function CanliKavsakSayfasi() {
  const { mesaj, sonYesil, durum, backendTanimli, sonrakiDeneme } = useCanliKavsak(1);
  const { dil, m } = useDil();
  const c = m.canli;
  const yedek = mesaj?.kaynak === "sabit_yedek";

  const toplamKuyruk = mesaj?.seritler.reduce((a, s) => a + s.kuyruk_arac, 0) ?? 0;
  const cizimOzeti = mesaj
    ? c.cizimOzeti(c.faz[mesaj.aktif_faz], toplamKuyruk)
    : "";

  return (
    <>
      {yedek && (
        <div className="yedek-bandi" role="alert">
          <strong>{c.yedekBaslik}</strong> {c.yedekMetin}
        </div>
      )}

      <p className="ust-bilgi">{m.ortak.kavsakAdi}</p>
      <h1>{c.baslik}</h1>
      <p className="giris">{c.giris}</p>

      {durum === "ornek" && (
        <div className="not" role="status">
          <p>
            {backendTanimli ? c.baglanamadi(sonrakiDeneme) : c.bagliDegil}
            {c.ornekAkis}
          </p>
        </div>
      )}

      {!mesaj ? (
        <p className="yukleniyor" role="status">{c.baglaniyor}</p>
      ) : (
        <div className="canli-duzen">
          <figure className="canli-cizim">
            <KavsakCizimi mesaj={mesaj} sonYesil={sonYesil} ozet={cizimOzeti} kollar={c.kol} />
            <figcaption>{c.cizimAciklama}</figcaption>
          </figure>

          <div className="canli-yan">
            <dl className="durum-listesi">
              <div>
                <dt>{c.isik}</dt>
                <dd>{c.faz[mesaj.aktif_faz]}</dd>
              </div>
              <div>
                <dt>{c.kontrol}</dt>
                <dd className={yedek ? "kontrol-yedek" : undefined}>{yedek ? c.kontrolYedek : m.ortak.yapayZeka}</dd>
              </div>
              <div>
                <dt>{c.saat}</dt>
                <dd>
                  {saat(mesaj.zaman_sn)} <span className="soluk">/ {saat(SIMULASYON_SURESI_SN)}</span>
                </dd>
              </div>
              <div>
                <dt>{c.veri}</dt>
                <dd>{durum === "canli" ? c.veriCanli : c.veriOrnek}</dd>
              </div>
            </dl>

            <table className="sonuc serit-tablosu">
              <caption>{c.seritler}</caption>
              <thead>
                <tr>
                  <th scope="col">{c.serit}</th>
                  <th scope="col">{c.kuyruk}</th>
                  <th scope="col">{c.bekleme}</th>
                </tr>
              </thead>
              <tbody>
                {mesaj.seritler.map((s) => (
                  <tr key={s.id}>
                    <th scope="row">{c.seritAdi[s.id] ?? s.id}</th>
                    <td>{s.kuyruk_arac} {s.kuyruk_arac === 1 ? m.ortak.aracTekil : m.ortak.arac}</td>
                    <td>{sayi(s.bekleme_sn, 1, dil)} {m.ortak.sn}</td>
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
