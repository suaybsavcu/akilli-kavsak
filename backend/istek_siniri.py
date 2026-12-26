"""Istek siniri (rate limit): bir kisi belli surede en fazla N istek atabilir.

Neden? Simulasyon pahali bir istir (dakikalarca CPU yer). Sinir olmasa biri saniyede
yuzlerce istek atip sunucuyu kilitleyebilir (DoS). Ayrica API anahtarini deneme-yanilma
ile bulmaya calisan birini de yavaslatir.

Yontem: kayan pencere (sliding window). Her anahtar icin son isteklerin zamanlarini tutariz;
pencereden (ornegin 60 sn) eski olanlari atar, kalanlari sayariz. Sinir dolmussa 429 doneriz
ve ``Retry-After`` basliginda kac saniye beklemesi gerektigini soyleriz.

Not: Sayaclar bellekte durur. Sunucu yeniden baslarsa sifirlanir ve birden fazla
sunucu kopyasi (worker) calisirsa her biri ayri sayar. Tek sunucu icin yeterli; buyurse
Redis gibi ortak bir depoya tasinir.
"""

from __future__ import annotations

import threading
import time
from collections import deque

from fastapi import HTTPException, Request, status

import denetim


def ip_adresi(request: Request) -> str:
    """Istegi atanin IP adresi.

    ``X-Forwarded-For`` basligina bilerek GUVENMIYORUZ: istemci onu istedigi gibi
    yazabilir ve her istekte farkli IP uydurup siniri atlatabilir. Ters vekil arkasinda
    basligi uvicorn okur, o da yalnizca ``FORWARDED_ALLOW_IPS``'teki vekilden gelirse;
    ``client.host`` buraya zaten gercek IP olarak gelir (bkz. security/SUNUCU.md).
    """
    return request.client.host if request.client else "bilinmiyor"


class IstekSiniri:
    def __init__(self, ad: str, limit: int, pencere_sn: float = 60.0) -> None:
        self.ad = ad
        self.limit = limit
        self.pencere_sn = pencere_sn
        self._zamanlar: dict[str, deque[float]] = {}
        self._uyarilanlar: set[str] = set()
        self._kilit = threading.Lock()
        self._sayac = 0

    def _eskileri_temizle(self, simdi: float) -> None:
        """Uzun suredir istek atmayanlarin kaydini siler; bellek sonsuza kadar buyumesin."""
        sinir = simdi - self.pencere_sn
        for kim in [k for k, q in self._zamanlar.items() if not q or q[-1] <= sinir]:
            del self._zamanlar[kim]
            self._uyarilanlar.discard(kim)

    def izin_ver(self, kim: str) -> tuple[bool, int]:
        """(izin var mi, kac saniye beklemeli) dondurur."""
        simdi = time.monotonic()  # saat geri alinsa bile bozulmayan zaman
        with self._kilit:
            self._sayac += 1
            if self._sayac % 1000 == 0:
                self._eskileri_temizle(simdi)

            q = self._zamanlar.setdefault(kim, deque())
            while q and q[0] <= simdi - self.pencere_sn:
                q.popleft()

            if len(q) >= self.limit:
                bekle = int(q[0] + self.pencere_sn - simdi) + 1
                return False, bekle

            q.append(simdi)
            self._uyarilanlar.discard(kim)
            return True, 0

    def kontrol(self, kim: str, ip: str) -> None:
        """Sinir asildiysa 429 firlatir."""
        izin, bekle = self.izin_ver(kim)
        if izin:
            return

        # Her reddedilen istegi loglarsak saldirgan log dosyasini sisirebilir.
        # Bu yuzden bir pencerede yalnizca ILK reddi yaziyoruz.
        with self._kilit:
            ilk_kez = kim not in self._uyarilanlar
            self._uyarilanlar.add(kim)
        if ilk_kez:
            denetim.kaydet("istek_siniri_asildi", sinir=self.ad, kim=kim, ip=ip)

        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Cok fazla istek. Biraz sonra tekrar deneyin.",
            headers={"Retry-After": str(bekle)},
        )

    def sifirla(self) -> None:
        with self._kilit:
            self._zamanlar.clear()
            self._uyarilanlar.clear()
