/* Ikana — latogatomeres.
   Ketto fut egymas mellett:
   1. A sutimentes szamlalo, ami mindenkit megszamol, es semmit nem tesz a gepre.
   2. A Google Analytics, ami sutizik — ez csak akkor indul, ha a latogato elfogadta.
*/
(function () {
  "use strict";

  var GA_AZONOSITO = "G-HMGV4FYX32";
  var CF_JELZO = "217b8ce4af134d57bd5108aacf60263a";   /* Cloudflare Web Analytics */
  var FB_KEPPONT = "4246407398827511";                /* Meta-keppont */
  var KULCS = "ikana-sutik";

  function olvas() {
    try { return window.localStorage.getItem(KULCS); } catch (e) { return null; }
  }
  function ir(ertek) {
    try { window.localStorage.setItem(KULCS, ertek); } catch (e) {}
  }

  /* ---- 1. sutimentes szamlalo: mindig fut ---- */
  function sutimentes() {
    if (!CF_JELZO) return;
    var s = document.createElement("script");
    s.defer = true;
    s.src = "https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon", '{"token":"' + CF_JELZO + '"}');
    document.head.appendChild(s);
  }

  /* ---- 2. Google Analytics: csak elfogadas utan ---- */
  function google() {
    if (!GA_AZONOSITO || window.__ikanaGa) return;
    window.__ikanaGa = true;

    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_AZONOSITO;
    document.head.appendChild(s);

    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag("js", new Date());
    gtag("config", GA_AZONOSITO, { anonymize_ip: true });
  }

  /* ---- 3. Meta-keppont: csak elfogadas utan ---- */
  function facebook() {
    if (!FB_KEPPONT || window.__ikanaFb) return;
    window.__ikanaFb = true;

    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0";
      n.queue = []; t = b.createElement(e); t.async = !0; t.src = v;
      s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    }(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");

    window.fbq("init", FB_KEPPONT);
    window.fbq("track", "PageView");
  }

  /* ---- a sav ---- */
  function sav() {
    var doboz = document.createElement("div");
    doboz.className = "sutisav";
    doboz.setAttribute("role", "dialog");
    doboz.setAttribute("aria-label", "Sütik");
    doboz.innerHTML =
      '<p class="sutisav-szoveg">Szeretném látni, hányan olvassák ezt az oldalt. ' +
      'Ehhez a Google és a Facebook mérője egy-egy sütit tenne a gépedre. ' +
      'Enélkül is ugyanúgy olvashatsz mindent, semmiről nem maradsz le. ' +
      '<a href="/jog/adatkezeles.html">Bővebben</a></p>' +
      '<div class="sutisav-gombok">' +
      '<button type="button" class="sutisav-gomb sutisav-fo" data-valasz="igen">Rendben</button>' +
      '<button type="button" class="sutisav-gomb" data-valasz="nem">Nem kérem</button>' +
      "</div>";

    var stilus = document.createElement("style");
    stilus.textContent =
      ".sutisav{position:fixed;left:0;right:0;bottom:0;z-index:9999;" +
      "background:#FBF7EF;border-top:1px solid #CFC9BE;" +
      "box-shadow:0 -6px 24px rgba(40,34,26,.10);" +
      "padding:16px 20px;display:flex;gap:16px;align-items:center;" +
      "justify-content:center;flex-wrap:wrap;" +
      'font:400 .94rem/1.6 "Spectral",Georgia,serif;color:#2A2724}' +
      ".sutisav-szoveg{margin:0;max-width:40rem}" +
      ".sutisav-szoveg a{color:#3C6C75}" +
      ".sutisav-gombok{display:flex;gap:10px;flex-shrink:0}" +
      ".sutisav-gomb{padding:10px 18px;border:1px solid #CFC9BE;border-radius:4px;" +
      "background:transparent;color:#2A2724;cursor:pointer;" +
      'font:400 .92rem/1.2 "Spectral",Georgia,serif}' +
      ".sutisav-gomb:hover{background:#F2EFE6}" +
      ".sutisav-fo{background:#3C6C75;border-color:#3C6C75;color:#FDFBF6}" +
      ".sutisav-fo:hover{filter:brightness(1.1);background:#3C6C75}" +
      "@media(max-width:620px){.sutisav{padding:14px 16px;font-size:.88rem}" +
      ".sutisav-gombok{width:100%}.sutisav-gomb{flex:1}}";

    document.head.appendChild(stilus);
    document.body.appendChild(doboz);

    doboz.addEventListener("click", function (e) {
      var g = e.target.closest ? e.target.closest("[data-valasz]") : null;
      if (!g) return;
      var valasz = g.getAttribute("data-valasz");
      ir(valasz);
      doboz.parentNode.removeChild(doboz);
      if (valasz === "igen") { google(); facebook(); }
    });
  }

  function indul() {
    sutimentes();
    var dontes = olvas();
    if (dontes === "igen") { google(); facebook(); return; }
    if (dontes === "nem") { return; }
    sav();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", indul);
  } else {
    indul();
  }
})();
