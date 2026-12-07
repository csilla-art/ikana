/**
 * IKANA — feliratkozás-kezelő
 * Google Apps Script. Nem kell hozzá se Netlify, se külső szolgáltató.
 *
 * Mit csinál:
 *   1. Fogadja az e-mail-címet a honlap űrlapjáról
 *   2. Beírja egy Google Táblázatba (dátummal)
 *   3. Azonnal kiküldi az évkört a feliratkozónak
 *
 * A lista a te Google-fiókodban marad.
 */

// ——— EZT A KETTŐT KELL KITÖLTENI ———
var TABLAZAT_ID = '';                       // a Google Táblázat címéből a hosszú azonosító
var FELADO_NEV  = 'Ikana';                  // ez jelenik meg feladóként

// Az évkör oldala — ide küldi a levél az embert
var EVKOR_LINK  = 'https://csilla-art.github.io/ikana/#evkor';


function doPost(e) {
  try {
    var adat = JSON.parse(e.postData.contents);
    var cim  = String(adat.email || '').trim();

    if (!cim || cim.indexOf('@') < 1) {
      return valasz({ ok: false, hiba: 'ervenytelen cim' });
    }

    var lap = SpreadsheetApp.openById(TABLAZAT_ID).getSheets()[0];

    // Már feliratkozott? Akkor nem írjuk be újra, és nem küldünk újra levelet.
    var meglevo = lap.getRange(1, 1, Math.max(lap.getLastRow(), 1), 1).getValues();
    for (var i = 0; i < meglevo.length; i++) {
      if (String(meglevo[i][0]).trim().toLowerCase() === cim.toLowerCase()) {
        return valasz({ ok: true, megjegyzes: 'mar fent volt' });
      }
    }

    lap.appendRow([cim, new Date(), String(adat.honnan || '')]);
    kuldEvkor(cim);

    return valasz({ ok: true });

  } catch (hiba) {
    console.error(hiba);
    return valasz({ ok: false, hiba: String(hiba) });
  }
}


function kuldEvkor(cim) {
  var targy = 'Az évkör — ahogy ígértem';

  var szoveg =
    'Szia,\n\n' +
    'itt van az évkör, a nyolc ünneppel. Mindegyik alatt ott van, honnan való: ' +
    'melyik kötetből, melyik fejezetből. Ahol nem néprajzi gyűjtés, hanem a saját ' +
    'rendszerem, azt is kiírtam.\n\n' +
    EVKOR_LINK + '\n\n' +
    'Egy dolgot érdemes tudni róla: nem nyolc témáról szól. Egy dolgot viszel át ' +
    'mind a nyolcon, és a következő télen más lesz, mint amikor elkezdted.\n\n' +
    'Minden ünnep napján küldök egy rövid üzenetet, hogy aznap mi a dolgod vele. ' +
    'Semmi mást nem küldök, és bármikor leiratkozhatsz.\n\n' +
    'Farkas Csilla\n';

  var html =
    '<div style="font:16px/1.65 Georgia,serif;color:#1f2920;max-width:34rem">' +
    '<p>Szia,</p>' +
    '<p>itt van az évkör, a nyolc ünneppel. Mindegyik alatt ott van, honnan való: ' +
    'melyik kötetből, melyik fejezetből. Ahol nem néprajzi gyűjtés, hanem a saját ' +
    'rendszerem, azt is kiírtam.</p>' +
    '<p style="margin:26px 0"><a href="' + EVKOR_LINK + '" ' +
    'style="display:inline-block;padding:13px 22px;background:#2f6b59;color:#f6f3ec;' +
    'text-decoration:none;border-radius:7px;font:600 15px/1.3 Georgia,serif">' +
    'Az évkör megnyitása</a></p>' +
    '<p>Egy dolgot érdemes tudni róla: nem nyolc témáról szól. <b>Egy dolgot</b> viszel ' +
    'át mind a nyolcon, és a következő télen más lesz, mint amikor elkezdted.</p>' +
    '<p>Minden ünnep napján küldök egy rövid üzenetet, hogy aznap mi a dolgod vele. ' +
    'Semmi mást nem küldök, és bármikor leiratkozhatsz.</p>' +
    '<p style="margin-top:26px">Farkas Csilla</p>' +
    '</div>';

  MailApp.sendEmail({
    to: cim,
    subject: targy,
    body: szoveg,
    htmlBody: html,
    name: FELADO_NEV
  });
}


function valasz(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}


/** Próba: futtasd egyszer a szerkesztőből, a saját címedre. */
function proba() {
  kuldEvkor(Session.getActiveUser().getEmail());
}


/* ============================================================
   ÜNNEPI ÜZENETEK — ezek maguktól mennek ki
   Napi egyszer lefut, megnézi a dátumot, és ha ünnep van,
   kiküldi az aznapi üzenetet mindenkinek a listán.
   ============================================================ */

var UNNEPEK = [
  { ho:12, nap:21, nev:'Téli napforduló',          ige:'kiválasztod',
    mit:'Írj fel egy papírra EGY dolgot. Olyat, ami egy évig tart, és amiről most nem tudod, sikerül-e. Tedd el oda, ahol egy év múlva megtalálod.' },
  { ho:2,  nap:2,  nev:'A törvény ünnepe',         ige:'megnevezed',
    mit:'Írj le három szabályt, ami szerint a házadban éltek, és amit soha nem mondott ki senki. Mindegyik mellé írd oda, kitől van. Húzd alá azt az egyet, amelyik az utadban áll.' },
  { ho:3,  nap:20, nev:'Tavaszi napéjegyenlőség',  ige:'helyet adsz',
    mit:'Nevezz meg egy dolgot, amit abbahagysz, hogy a tiédnek helye legyen. Ne azt, ami rossz — azt, ami jó, de nem fér el.' },
  { ho:5,  nap:1,  nev:'Életfa ünnep',             ige:'kimondod',
    mit:'Mondd meg egy embernek, hogy mit csinálsz. Egy mondat elég. Ne kérj tőle semmit, és ne magyarázd meg.' },
  { ho:6,  nap:21, nev:'Ispiláng',                 ige:'megállsz',
    mit:'Ma ne dolgozz rajta. Ülj le valahova, ahol látod az eget, és nézd meg, mennyi van meg belőle. Ne javíts rajta semmit.' },
  { ho:8,  nap:15, nev:'Ikana ünnepe',             ige:'hátranézel',
    mit:'Nevezz meg három asszonyt visszafelé — anyádat, az ő anyját, annak az anyját. Ha nem tudod a nevüket, azt mondd: nem tudom a nevét. Az is mondás.' },
  { ho:9,  nap:22, nev:'Őszi napéjegyenlőség',     ige:'elszámolsz',
    mit:'Vedd elő a decemberi papírt, és olvasd el. Írd alá egy mondatban, hol áll. Három válasz lehet, és mind a három rendben van: megvan; nem jött össze; vagy közben kiderült, hogy nem is azt akartad.' },
  { ho:11, nap:1,  nev:'A küszöb ünnepe',          ige:'átviszed',
    mit:'Nevezd meg, mi halt el belőle az év során, és mondd ki, hogy letetted. Gyújts egy gyertyát, és tedd az ablakba. Reggel fújd el.' }
];


/** Ezt kell napi időzítőre tenni. Magától eldönti, van-e ma dolga. */
function unnepiKorlevel() {
  var ma = new Date();
  var mai = null;

  for (var i = 0; i < UNNEPEK.length; i++) {
    if (UNNEPEK[i].ho === ma.getMonth() + 1 && UNNEPEK[i].nap === ma.getDate()) {
      mai = UNNEPEK[i];
      break;
    }
  }
  if (!mai) return;                       // ma nincs ünnep, nem csinál semmit

  var lap = SpreadsheetApp.openById(TABLAZAT_ID).getSheets()[0];
  var sorok = lap.getLastRow();
  if (!sorok) return;

  var cimek = lap.getRange(1, 1, sorok, 1).getValues();
  var maradek = MailApp.getRemainingDailyQuota();

  for (var j = 0; j < cimek.length; j++) {
    var cim = String(cimek[j][0]).trim();
    if (!cim || cim.indexOf('@') < 1) continue;
    if (maradek <= 0) {
      console.warn('Elfogyott a napi keret. Kiküldve: ' + j + ' / ' + cimek.length);
      break;
    }
    try {
      kuldUnnep(cim, mai);
      maradek--;
    } catch (hiba) {
      console.error(cim + ' — ' + hiba);
    }
  }
}


function kuldUnnep(cim, u) {
  var html =
    '<div style="font:16px/1.65 Georgia,serif;color:#1f2920;max-width:34rem">' +
    '<p style="font:500 12px/1 monospace;letter-spacing:.2em;text-transform:uppercase;color:#8a6a2f">Ma ünnep van</p>' +
    '<h2 style="font:400 24px/1.3 Georgia,serif;margin:6px 0 4px">' + u.nev + '</h2>' +
    '<p style="color:#55604f;margin:0 0 22px">· ' + u.ige + '</p>' +
    '<p><b>Az egy mozdulat:</b> ' + u.mit + '</p>' +
    '<p style="color:#55604f;font-size:15px">Öt percbe belefér, egyedül is megy, és az kell hozzá, ami már a házban van. ' +
    'A bővebb változat — a szertartás — az évkörben van leírva.</p>' +
    '<p style="margin:24px 0"><a href="' + EVKOR_LINK + '" ' +
    'style="color:#2f6b59">Az évkör megnyitása</a></p>' +
    '<p style="margin-top:26px">Farkas Csilla</p>' +
    '</div>';

  MailApp.sendEmail({
    to: cim,
    subject: u.nev + ' — ' + u.ige,
    body: 'Ma ünnep van: ' + u.nev + ' · ' + u.ige + '\n\nAz egy mozdulat: ' + u.mit +
          '\n\nA bővebb változat az évkörben: ' + EVKOR_LINK + '\n\nFarkas Csilla',
    htmlBody: html,
    name: FELADO_NEV
  });
}


/** Egyszer futtasd le: beállítja a napi időzítőt. Utána magától megy. */
function idozitoBeallitas() {
  var regiek = ScriptApp.getProjectTriggers();
  for (var i = 0; i < regiek.length; i++) {
    if (regiek[i].getHandlerFunction() === 'unnepiKorlevel') {
      ScriptApp.deleteTrigger(regiek[i]);
    }
  }
  ScriptApp.newTrigger('unnepiKorlevel')
    .timeBased()
    .atHour(7)
    .everyDays(1)
    .inTimezone('Europe/Budapest')
    .create();
  console.log('Kész. Minden reggel 7 körül megnézi, van-e ünnep.');
}
