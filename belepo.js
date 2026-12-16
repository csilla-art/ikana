/* Ikana — személyes belépő.
   A leckék kulcsát nem a résztvevő tudja, hanem a rendszer adja oda a böngészőjének,
   miután ellenőrizte: fizetett-e, nincs-e visszavonva, és hányadik hetében jár. */
(function () {
  "use strict";

  var VEGPONT = "https://script.google.com/macros/s/AKfycbz7_YbZlpBvT3ZyXhfNlnq5h1YXlUd-JYkETBUbNDcOZTyCNDdFSQcN4e6QrA-o5Ehc/exec";

  function hiv(parok) {
    var sor = Object.keys(parok).map(function (k) {
      return encodeURIComponent(k) + "=" + encodeURIComponent(parok[k]);
    }).join("&");
    return fetch(VEGPONT + "?" + sor, { cache: "no-store" }).then(function (r) {
      return r.json();
    });
  }

  function uzenet(v) {
    var h = v && v.hiba;
    if (h === "lejart havi") return "A havi részlet nem érkezett meg. Ha már elutaltad, szólj, és azonnal megnyitom.";
    if (h === "visszavonva") return "Ez a belépő már nem él. Írj nekem, és rendezzük.";
    if (h === "nincs fizetes") return "Ehhez a címhez még nem érkezett fizetés.";
    if (h === "nincs sajat jelszo") return "Ehhez a címhez még nincs saját jelszó. Lépj be a levélben kapott linkkel, és ott beállíthatod.";
    return "Ez most nem nyitotta meg. Nézd meg a levélben kapott linket.";
  }

  window.IKANA_BELEPO = {
    kulcsKoddal:    function (k)          { return hiv({ mod: "kulcs", k: k }); },
    kulcsJelszoval: function (cim, jel)   { return hiv({ mod: "kulcs", cim: cim, jelszo: jel }); },
    linketKer:      function (cim)        { return hiv({ mod: "emlekezteto", cim: cim }); },
    jelszotBeallit: function (k, uj)      { return hiv({ mod: "jelszo", k: k, uj: uj }); },
    kodAzUrlbol:    function () {
      var m = String(location.search || "").match(/[?&]k=([A-Za-z0-9]+)/);
      return m ? m[1] : null;
    },
    kodElrejt: function () {
      try { history.replaceState(null, "", location.pathname); } catch (e) {}
    },
    uzenet: uzenet
  };
})();
