"use client";
// Medição de acessos sem cookie: cada página vista vai para o mesmo coletor do site da Zuper (zuperdata.com.br/api/e),
// que grava no painel admin.zuperdata.com.br separado por site. O visitante é contado por um código diário calculado no
// servidor (o IP não é gravado), então não há nada guardado no navegador e não precisa de aviso de cookies.
// Robôs e prévias de link ficam de fora no coletor. Para não contar a si mesmo: abra uma vez com ?nao-contar=1
// (desliga só neste navegador; ?nao-contar=0 liga de novo).
import { useEffect, useRef } from "react";
import { usePathname } from "next/navigation";

const COLETOR = "https://zuperdata.com.br/api/e";
const CLIQUES = ["gclid", "fbclid", "ttclid", "msclkid", "wbraid", "gbraid"];

function desligado(): boolean {
  if (typeof window === "undefined") return true;
  if (!/(^|\.)zuperdata\.com\.br$/.test(window.location.hostname)) return true; // só conta no domínio oficial
  try {
    const q = new URLSearchParams(window.location.search);
    if (q.get("nao-contar") === "1") localStorage.setItem("zfi-nao-contar", "1");
    if (q.get("nao-contar") === "0") localStorage.removeItem("zfi-nao-contar");
    return localStorage.getItem("zfi-nao-contar") === "1";
  } catch {
    return false;
  }
}

function enviar(d: Record<string, unknown>, beacon = false) {
  const corpo = JSON.stringify(d);
  try {
    // text/plain: o navegador envia direto, sem pedido prévio de permissão entre domínios
    if (beacon && navigator.sendBeacon && navigator.sendBeacon(COLETOR, new Blob([corpo], { type: "text/plain" }))) return;
    fetch(COLETOR, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, body: corpo, keepalive: true }).catch(() => {});
  } catch {
    /* sem rede: tudo bem */
  }
}

export default function Medidor() {
  const caminho = usePathname();
  const inicial = useRef<Record<string, string | null> | null>(null);
  const pagina = useRef<{ caminho: string; ativo: number; desde: number | null; mandou: boolean } | null>(null);

  function sair() {
    const p = pagina.current;
    if (!p || p.mandou) return;
    if (p.desde) { p.ativo += Date.now() - p.desde; p.desde = null; }
    p.mandou = true;
    enviar({ tipo: "saida", caminho: p.caminho, duracao: Math.round(p.ativo / 1000) }, true);
  }

  useEffect(() => {
    if (desligado()) return;
    // origem e etiquetas (utm) valem para a visita inteira: lidas só na primeira página
    if (!inicial.current) {
      const q = new URLSearchParams(window.location.search);
      inicial.current = {
        ref: document.referrer || "",
        utm_source: q.get("utm_source"), utm_medium: q.get("utm_medium"), utm_campaign: q.get("utm_campaign"),
        utm_term: q.get("utm_term"), utm_content: q.get("utm_content"),
        clique: CLIQUES.find((k) => q.has(k)) ?? null,
      };
    } else {
      sair(); // trocou de página dentro do site: fecha o tempo da anterior
    }
    pagina.current = { caminho, ativo: 0, desde: document.visibilityState === "visible" ? Date.now() : null, mandou: false };
    const titulo = setTimeout(() => {
      enviar({
        tipo: "visita", caminho, titulo: (document.title || "").slice(0, 150),
        tela: window.screen ? `${window.screen.width}x${window.screen.height}` : "", idioma: navigator.language || "",
        ...inicial.current,
      });
      if (inicial.current) inicial.current = { ...inicial.current, ref: "", utm_source: null, utm_medium: null, utm_campaign: null, utm_term: null, utm_content: null, clique: null };
    }, 300);
    return () => clearTimeout(titulo);
  }, [caminho]);

  useEffect(() => {
    if (desligado()) return;
    const visivel = () => {
      const p = pagina.current;
      if (!p) return;
      if (document.visibilityState === "hidden") sair();
      else if (!p.desde && !p.mandou) p.desde = Date.now();
    };
    document.addEventListener("visibilitychange", visivel);
    window.addEventListener("pagehide", sair);
    return () => { document.removeEventListener("visibilitychange", visivel); window.removeEventListener("pagehide", sair); };
  }, []);

  return null;
}
