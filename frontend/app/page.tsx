import Link from "next/link";

export default function AnaSayfa() {
  return (
    <>
      <section className="giris">
        <div>
          <p className="etiket">KVŞ-01 · Diyarbakır prototip kavşağı</p>
          <h1>
            Işık süresini <span>trafik</span> belirlesin.
          </h1>
          <p>
            Yapay zekâ kavşaktaki kuyruklara bakıp her 10 saniyede hangi yönün yeşil yanacağına karar veriyor.
            Bu panel, sabit süreli ışığa göre ne kazandırdığını gösterir.
          </p>
          <Link href="/kiyas" className="buton">Kıyas ekranını aç →</Link>
        </div>

        <div className="direk" aria-hidden>
          <div className="kafa">
            <span className="lamba" />
            <span className="lamba" />
            <span className="lamba yesil" />
          </div>
          <span className="direk-govde" />
        </div>
      </section>

      <div className="olgular">
        <div>
          <span className="etiket">Karar aralığı</span>
          <b>10 sn</b>
          <small>Her adımda yeşil yön yeniden seçilir.</small>
        </div>
        <div>
          <span className="etiket">Senaryo</span>
          <b>4</b>
          <small>Varsayılan, sabah pik, akşam pik, gece.</small>
        </div>
        <div>
          <span className="etiket">Fail-safe</span>
          <b>Sabit program</b>
          <small>Yapay zekâ susarsa ışıklar kendiliğinden sabite döner.</small>
        </div>
      </div>
    </>
  );
}
