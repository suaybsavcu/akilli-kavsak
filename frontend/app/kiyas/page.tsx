"use client";

import { useCallback, useEffect, useState } from "react";
import KucukGrafik from "@/components/KucukGrafik";
import { calismaOzetiGetir, ozetGetir, type OzetSonucu } from "@/lib/api";
import { SENARYO_ADI } from "@/lib/senaryolar";
import { farkYuzdesi, sayi } from "@/lib/bicim";


type Satir = { ad: string; kisaAd: string; birim: string; basamak: number; sabit: number; ai: number; azIyi: boolean; fark?: number };

export default function KiyasSayfasi() {
  const [sonuc, setSonuc] = useState<OzetSonucu | null>(null);
  const [deneniyor, setDeneniyor] = useState(false);

  const getir = useCallback(async () => {
    setDeneniyor(true);
    setSonuc(await ozetGetir(1));
    setDeneniyor(false);
  }, []);

  useEffect(() => {
    let iptal = false;
    // Senaryo sayfasından gelindiyse adreste ?calisma=<run_id> olur: o çalışmanın sonucu gösterilir.
    const calisma = new URLSearchParams(window.location.search).get("calisma");
    (calisma ? calismaOzetiGetir(1, calisma) : ozetGetir(1)).then((s) => {
      if (!iptal) setSonuc(s);
    });
    return () => {
      iptal = true;
    };
  }, []);

  return (
    <>
      <p className="ust-bilgi">Simülasyon sonucu</p>
      <h1>Sabit süreli ışık ile yapay zekâ kıyası</h1>
      <p className="giris">
        Aynı kavşak, aynı trafik. Bir koşuda ışıklar sabit programla, diğerinde her 10 saniyede bir karar veren
        yapay zekâ ajanıyla yönetildi.
      </p>

      {!sonuc ? <Yukleniyor /> : <Sonuc sonuc={sonuc} deneniyor={deneniyor} tekrarDene={getir} />}

      <section className="yontem" aria-labelledby="yontem-baslik">
        <h2 id="yontem-baslik">Nasıl ölçüldü?</h2>
        <ul>
          <li>
            Kavşak <a href="https://eclipse.dev/sumo/">SUMO</a> trafik simülatöründe kuruldu: iki yönlü, iki şeritli ana
            bulvar ve tek şeritli iki yan yol.
          </li>
          <li>Simülasyon 1 saat (3600 sn) sürdü. Varsayılan senaryoda saatte yaklaşık 2240 araç kavşağa geliyor.</li>
          <li>
            Yapay zekâ bir DQN ajanı. Her 10 saniyede hangi yönün yeşil yanacağını seçiyor; yeşil en az 10 sn, sarı 3 sn.
          </li>
          <li>İki koşu aynı rastgelelik tohumuyla çalıştı, yani kavşağa aynı araçlar aynı anda geldi.</li>
          <li>Süreler, SUMO&apos;nun her araç için tuttuğu yolculuk kaydından (tripinfo) hesaplandı.</li>
        </ul>
      </section>
    </>
  );
}

function Sonuc({ sonuc, deneniyor, tekrarDene }: { sonuc: OzetSonucu; deneniyor: boolean; tekrarDene: () => void }) {
  const { ozet, kaynak, neden, calisma } = sonuc;
  const satirlar: Satir[] = [
    { ad: "Araç başı ortalama bekleme", kisaAd: "Ortalama bekleme", birim: "sn", basamak: 1, sabit: ozet.sabit.ort_bekleme_sn, ai: ozet.ai.ort_bekleme_sn, azIyi: true, fark: ozet.fark_yuzde.bekleme },
    { ad: "Ortalama yolculuk süresi", kisaAd: "Ortalama yolculuk", birim: "sn", basamak: 1, sabit: ozet.sabit.ort_yolculuk_sn, ai: ozet.ai.ort_yolculuk_sn, azIyi: true, fark: ozet.fark_yuzde.yolculuk },
    { ad: "Kavşaktan geçen araç", kisaAd: "Geçen araç", birim: "araç", basamak: 0, sabit: ozet.sabit.gecen_arac, ai: ozet.ai.gecen_arac, azIyi: false },
  ];

  return (
    <>
      <dl className="kunye">
        <div><dt>Kavşak</dt><dd>{ozet.ad}</dd></div>
        <div><dt>Senaryo</dt><dd>{SENARYO_ADI[ozet.senaryo] ?? ozet.senaryo}</dd></div>
        <div><dt>Veri</dt><dd>{calisma ? `Senaryo çalışması ${calisma.slice(0, 8)}` : kaynak === "api" ? "Backend API" : "Kayıtlı sonuç"}</dd></div>
      </dl>

      {kaynak === "deneme" && (
        <div className="not" role="status">
          <p>
            Bu çalışma backend&apos;in deneme modunda yapıldı: simülasyon servisi henüz bağlı olmadığı için sayılar
            gerçek bir simülasyondan gelmiyor.
          </p>
        </div>
      )}

      {neden === "calisma-yok" && kaynak !== "ornek" && (
        <div className="not" role="status">
          <p>İstenen senaryo çalışması bulunamadı ya da henüz bitmedi. Kavşağın kayıtlı sonucu gösteriliyor.</p>
        </div>
      )}

      {kaynak === "ornek" && (
        <div className="not" role="status">
          <p>
            {neden === "adres-yok" ? "Panel henüz backend'e bağlı değil." : "Backend'e şu an ulaşılamıyor."} Gösterilen
            sayılar simülasyonun kayıtlı sonucu.
          </p>
          {neden === "ulasilamadi" && (
            <button type="button" className="ikincil-buton" onClick={tekrarDene} disabled={deneniyor}>
              {deneniyor ? "Deneniyor…" : "Tekrar dene"}
            </button>
          )}
        </div>
      )}

      <div className="tablo-sarmal">
        <table className="sonuc">
          <caption>Sonuç</caption>
          <thead>
            <tr>
              <th scope="col">Ölçü</th>
              <th scope="col"><span className="uzun">Sabit süreli ışık</span><span className="kisa">Sabit</span></th>
              <th scope="col">Yapay zekâ</th>
              <th scope="col">Fark</th>
            </tr>
          </thead>
          <tbody>
            {satirlar.map((s) => (
              <tr key={s.ad}>
                <th scope="row"><span className="uzun">{s.ad}</span><span className="kisa">{s.kisaAd}</span></th>
                <td>{sayi(s.sabit, s.basamak)} {s.birim}</td>
                <td className="ai">{sayi(s.ai, s.basamak)} {s.birim}</td>
                <td><Fark satir={s} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="dipnot">Bekleme: aracın kırmızıda ya da kuyrukta durduğu süre. Yolculuk: araç ağa girdiğinden çıkana kadar geçen süre.</p>

      <section className="sekil" aria-labelledby="sekil-baslik">
        <div className="sekil-ust">
          <h2 id="sekil-baslik">Grafik</h2>
          <ul className="lejant">
            <li><i style={{ background: "var(--seri-sabit)" }} aria-hidden />Sabit süreli ışık</li>
            <li><i style={{ background: "var(--seri-ai)" }} aria-hidden />Yapay zekâ</li>
          </ul>
        </div>
        <div className="paneller">
          {satirlar.map((s) => (
            <KucukGrafik
              key={s.ad}
              baslik={s.kisaAd}
              birim={s.birim}
              seriler={[
                { ad: "Sabit süreli ışık", kisa: "Sabit", deger: s.sabit, metin: sayi(s.sabit, s.basamak), renk: "var(--seri-sabit)" },
                { ad: "Yapay zekâ", kisa: "Yapay zekâ", deger: s.ai, metin: sayi(s.ai, s.basamak), renk: "var(--seri-ai)" },
              ]}
            />
          ))}
        </div>
      </section>
    </>
  );
}

function Fark({ satir }: { satir: Satir }) {
  const yuzde = satir.fark ?? farkYuzdesi(satir.sabit, satir.ai);
  const iyi = satir.azIyi ? yuzde < 0 : yuzde > 0;
  const sinif = yuzde === 0 ? undefined : iyi ? "fark-iyi" : "fark-kotu";
  if (!satir.azIyi) {
    const adet = satir.ai - satir.sabit;
    return <span className={sinif}>{adet >= 0 ? "+" : "−"}{sayi(Math.abs(adet), 0)} {satir.birim} (%{sayi(Math.abs(yuzde))})</span>;
  }
  return <span className={sinif}>%{sayi(Math.abs(yuzde))} {yuzde <= 0 ? "daha az" : "daha fazla"}</span>;
}

function Yukleniyor() {
  return (
    <div role="status" aria-live="polite" style={{ marginBottom: 48 }}>
      <span style={{ position: "absolute", left: -9999 }}>Sonuçlar yükleniyor</span>
      <div className="iskelet" style={{ height: 18, width: "40%", marginBottom: 28 }} />
      {[0, 1, 2, 3].map((i) => (
        <div key={i} className="iskelet" style={{ height: 22, margin: "14px 0" }} />
      ))}
    </div>
  );
}
