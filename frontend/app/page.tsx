import Link from "next/link";

export default function AnaSayfa() {
  return (
    <section className="karsilama">
      <h1>Yeşil, trafiğe göre yansın.</h1>
      <p>
        Diyarbakır&apos;daki prototip kavşakta yapay zekâ, her 10 saniyede hangi yönün yeşil yanacağına
        karar veriyor. Bu panel, sabit süreli ışığa göre ne kazandırdığını gösterir.
      </p>
      <Link href="/kiyas" className="ana-buton">Sonuçları gör</Link>
      <p className="kucuk">Bir şey ters giderse ışıklar kendiliğinden sabit programa döner.</p>
    </section>
  );
}
