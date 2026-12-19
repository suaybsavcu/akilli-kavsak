"use client";

import { useCallback, useEffect, useSyncExternalStore } from "react";
import { type Metinler, METINLER } from "./metinler";

export type Dil = "tr" | "en";

const ANAHTAR = "akilli-kavsak-dil";
const OLAY = "akilli-kavsak-dil-degisti";

function oku(): Dil {
  try {
    return localStorage.getItem(ANAHTAR) === "en" ? "en" : "tr";
  } catch {
    return "tr";
  }
}

function abone(geriCagir: () => void) {
  window.addEventListener(OLAY, geriCagir);
  window.addEventListener("storage", geriCagir); // başka sekmede değişirse
  return () => {
    window.removeEventListener(OLAY, geriCagir);
    window.removeEventListener("storage", geriCagir);
  };
}

/** Seçili dil (tarayıcıda hatırlanır; sunucuda ve ilk açılışta Türkçe) ve o dilin metinleri. */
export function useDil(): { dil: Dil; m: Metinler; dilSec: (d: Dil) => void } {
  const dil = useSyncExternalStore(abone, oku, () => "tr" as Dil);

  useEffect(() => {
    document.documentElement.lang = dil;
  }, [dil]);

  const dilSec = useCallback((d: Dil) => {
    try {
      localStorage.setItem(ANAHTAR, d);
    } catch {
      /* gizli pencere vb.: yalnızca bu sayfa için geçerli olur */
    }
    window.dispatchEvent(new Event(OLAY));
  }, []);

  return { dil, m: METINLER[dil], dilSec };
}
