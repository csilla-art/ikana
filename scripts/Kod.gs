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
    'jó, hogy megérkeztél. Itt az évkör, a nyolc ünneppel. Mindegyik alatt ott van, ' +
    'honnan való: melyik kötetből, melyik fejezetből. Ahol nem néprajzi gyűjtés, hanem ' +
    'a saját rendszerem, azt is kiírtam.\n\n' +
    EVKOR_LINK + '\n\n' +
    'Mielőtt belenézel, egyvalamit hadd mondjak el. Ez egy csendesebb, szelídebb út. ' +
    'Nem kell megtagadnod semmit, amit eddig csináltál, és nem kell választanod: ' +
    'ha mást is jársz, és ezt is viszed mellette, az rendben van.\n\n' +
    'Senki nem mondhatja meg neked, mire van szükséged. Arra figyelj, mi az, ami ' +
    'megtart — és mi az, ami a sajátod lesz belőle.\n\n' +
    'Nem kell egyszerre mindent megértened. A nyolc állomás nem nyolc téma: egy dolgot ' +
    'viszel át mind a nyolcon, és a következő télen már máshol tartasz vele, mint most.\n\n' +
    'Minden ünnep előtt egy héttel küldök egy levelet: mi jön, mit szerezz be hozzá, ' +
    'és hogyan hangolódj rá addig. Hogy legyen időd készülni, és ne az ünnep reggelén ' +
    'kelljen gyertya után szaladnod.\n\n' +
    'Mást nem küldök, és bármikor leiratkozhatsz.\n\n' +
    'Jó utat benne,\n' +
    'Farkas Csilla\n';

  var html =
    '<div style="font:16px/1.65 Georgia,serif;color:#1f2920;max-width:34rem">' +
    '<p>Szia,</p>' +
    '<p>jó, hogy megérkeztél. Itt az évkör, a nyolc ünneppel. Mindegyik alatt ott van, ' +
    'honnan való: melyik kötetből, melyik fejezetből. Ahol nem néprajzi gyűjtés, hanem ' +
    'a saját rendszerem, azt is kiírtam.</p>' +
    '<p style="margin:26px 0"><a href="' + EVKOR_LINK + '" ' +
    'style="display:inline-block;padding:13px 22px;background:#2f6b59;color:#f6f3ec;' +
    'text-decoration:none;border-radius:7px;font:600 15px/1.3 Georgia,serif">' +
    'Az évkör megnyitása</a></p>' +
    '<p>Mielőtt belenézel, egyvalamit hadd mondjak el. <b>Ez egy csendesebb, szelídebb út.</b> ' +
    'Nem kell megtagadnod semmit, amit eddig csináltál, és nem kell választanod: ' +
    'ha mást is jársz, és ezt is viszed mellette, az rendben van.</p>' +
    '<p><b>Senki nem mondhatja meg neked, mire van szükséged.</b> Arra figyelj, mi az, ' +
    'ami megtart — és mi az, ami a sajátod lesz belőle.</p>' +
    '<p>Nem kell egyszerre mindent megértened. A nyolc állomás nem nyolc téma: ' +
    '<b>egy dolgot</b> viszel át mind a nyolcon, és a következő télen már máshol tartasz ' +
    'vele, mint most.</p>' +
    '<p><b>Minden ünnep előtt egy héttel küldök egy levelet:</b> mi jön, mit szerezz be ' +
    'hozzá, és hogyan hangolódj rá addig. Hogy legyen időd készülni, és ne az ünnep ' +
    'reggelén kelljen gyertya után szaladnod.</p>' +
    '<p style="color:#55604f;font-size:15px">Mást nem küldök, és bármikor leiratkozhatsz.</p>' +
    '<p style="margin-top:26px">Jó utat benne,<br>Farkas Csilla</p>' +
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
   ÜNNEPRE KÉSZÍTŐ LEVELEK
   Egy héttel az ünnep előtt megy ki, magától.
   Nem azt mondja meg, mit csinálj aznap, hanem hogy mi jön
   és mit szerezz be hozzá, amíg van rá egy heted.
   ============================================================ */

var UNNEPEK = [
  { kuldHo:12, kuldNap:14, ho:12, nap:21, nev:'Téli napforduló', ige:'kiválasztod',
    keszulj: 'Egy darab papír, és egy hely, ahol egy év múlva biztosan megtalálod. Ennyi kell hozzá. Ha szeretnél tüzet vagy gyertyát is napnyugtakor, azt szerezd be addig.',
    rahangolodas: 'Ez az év legsötétebb hete. Ne küzdj ellene. Ha korán elálmosodsz, aludj. Ha lassabb vagy, legyél lassabb. És amíg ez tart, figyeld, mi az, ami mégis mozdul benned — mert amit ilyenkor akarsz, az rendszerint igaz. Hagyd, hogy magától jöjjön fel. Nem kell eldöntened semmit a hét alatt.' },

  { kuldHo:1, kuldNap:26, ho:2, nap:2, nev:'A törvény ünnepe', ige:'megnevezed',
    keszulj: 'Egy gyertya, amit erre az egy célra teszel el — olyan, ami majd akkor ég, amikor baj van. Mellé egy mag és egy cserép föld.',
    rahangolodas: 'Ezen a héten arra figyelj, mikor feszülsz meg a saját házadban. Nem kell tudnod, miért. Csak vedd észre, hol szorul össze valami benned, és ha emlék jön hozzá, engedd oda. Azok a szabályok ott vannak, és maguktól elő fognak jönni.' },

  { kuldHo:3, kuldNap:13, ho:3, nap:20, nev:'Tavaszi napéjegyenlőség', ige:'helyet adsz',
    keszulj: 'Valami a tavalyi eltett készletből, ami itt elfogy. Egy cserép és valami, amit elvethetsz. Egy cetli.',
    rahangolodas: 'Most kezd hosszabb lenni a nappal, és a tested tudja ezt rólad. Figyeld, mire támad kedved ilyenkor — és arra is, mi fáraszt el azonnal. A kettő együtt mutatja meg, mi az, ami jó az életedben, de már nem fér el.' },

  { kuldHo:4, kuldNap:24, ho:5, nap:1, nev:'Életfa ünnep', ige:'kimondod',
    keszulj: 'Egy ág vagy kis fa, szalag és virág hozzá. Ha ez sok, egy ág is elég.',
    rahangolodas: 'Ezen a héten figyeld meg, kinek a jelenlétében lélegzel könnyebben. Ne gondold túl, és ne azt keresd, ki érdemli meg. Akinél megkönnyebbülsz, az lesz az.' },

  { kuldHo:6, kuldNap:14, ho:6, nap:21, nev:'Ispiláng', ige:'megállsz',
    keszulj: 'Ehhez nem kell beszerezned semmit. Egyvalamit viszont csinálj meg: szabadítsd fel a napot. Ez az egyetlen ünnep, amin nem dolgozunk magunkon.',
    rahangolodas: 'Ez az év leghosszabb napjának a hete, és a legtöbb fény, amit egész évben kapsz. Engedd meg magadnak, hogy jólessen. Ha öröm jön, ne tedd félre későbbre, és ne keress hozzá indokot.' },

  { kuldHo:8, kuldNap:8, ho:8, nap:15, nev:'Ikana ünnepe', ige:'hátranézel',
    keszulj: 'Zsineg vagy szalag a csokorhoz. És ha van még kit megkérdezned a családban, ezen a héten kérdezd meg — három asszony neve kell visszafelé.',
    rahangolodas: 'Ezen a héten engedd, hogy eszedbe jussanak. Ami jön, jöjjön: a jó is, a nehéz is, és az is, amiről azt hitted, régen elintézted. Nem kell rendezned őket, és nem kell megbocsátanod senkinek. Elég, hogy ott vannak, és te tudsz róluk.' },

  { kuldHo:9, kuldNap:15, ho:9, nap:22, nev:'Őszi napéjegyenlőség', ige:'elszámolsz',
    keszulj: 'Keresd elő a decemberi papírt, de ne olvasd el. Hagyd az ünnepre. Ha szeretnél eltenni valamit télire — befőtt, lekvár, egy üveg szárított tea —, ahhoz szerezd be, ami kell.',
    rahangolodas: 'Ezen a napon egyforma hosszú a nappal és az éjszaka, és ez jó hét arra, hogy ne húzz le magadban semmit. Figyeld, mi az, amire büszke vagy, és soha nem mondtad ki hangosan. Hagyd, hogy feljöjjön, és ne tegyél mellé rögtön egy de-t.' },

  { kuldHo:10, kuldNap:25, ho:11, nap:1, nev:'A küszöb ünnepe', ige:'átviszed',
    keszulj: 'Egy gyertya. Egy tányér és egy pohár, amit üresen teszel az asztalra.',
    rahangolodas: 'Ezen a héten ne tereld el magad, ha meglátogat egy emlék. Hagyd, hogy ott legyen, ameddig akar. Ha pedig friss a veszteség, és ez most sok, akkor ennyi is elég ebből a hétből — egy gyertyát meggyújtani önmagában is ünnep.' }
];


/** Napi időzítőn fut. Magától eldönti, van-e ma dolga. */
function unnepiKorlevel() {
  var ma = new Date();
  var mai = null;

  for (var i = 0; i < UNNEPEK.length; i++) {
    if (UNNEPEK[i].kuldHo === ma.getMonth() + 1 && UNNEPEK[i].kuldNap === ma.getDate()) {
      mai = UNNEPEK[i];
      break;
    }
  }
  if (!mai) return;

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
  var datum = u.ho + '. ' + u.nap + '.';

  var html =
    '<div style="font:16px/1.65 Georgia,serif;color:#1f2920;max-width:34rem">' +
    '<p style="font:500 12px/1 monospace;letter-spacing:.2em;text-transform:uppercase;color:#8a6a2f">Egy hét múlva</p>' +
    '<h2 style="font:400 24px/1.3 Georgia,serif;margin:6px 0 4px">' + u.nev + '</h2>' +
    '<p style="color:#55604f;margin:0 0 24px">' + datum + ' · ' + u.ige + '</p>' +
    '<p><b>Mit szerezz be:</b> ' + u.keszulj + '</p>' +
    '<p><b>Hogyan hangolódj rá:</b> ' + u.rahangolodas + '</p>' +
    '<p style="color:#55604f;font-size:15px;margin-top:22px">Az ünnep napján az egész öt percbe belefér, és az kell hozzá, ami akkor már a házban van. ' +
    'A bővebb változat — a szertartás — az évkörben van leírva, ha van rá időd vagy embered.</p>' +
    '<p style="margin:24px 0"><a href="' + EVKOR_LINK + '" style="color:#2f6b59">Az évkör megnyitása</a></p>' +
    '<p style="color:#55604f;font-size:15px">Ha kihagysz egyet, nem buktál meg. A következő állomáson felveszed azzal, amid van.</p>' +
    '<p style="margin-top:26px">Farkas Csilla</p>' +
    '</div>';

  var szoveg =
    'Egy hét múlva: ' + u.nev + ' (' + datum + ') · ' + u.ige + '\n\n' +
    'Mit szerezz be: ' + u.keszulj + '\n\n' +
    'Hogyan hangolódj rá: ' + u.rahangolodas + '\n\n' +
    'Az ünnep napján az egész öt percbe belefér. A bővebb változat az évkörben: ' + EVKOR_LINK + '\n\n' +
    'Ha kihagysz egyet, nem buktál meg. A következő állomáson felveszed azzal, amid van.\n\n' +
    'Farkas Csilla\n';

  MailApp.sendEmail({
    to: cim,
    subject: 'Egy hét múlva: ' + u.nev,
    body: szoveg,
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
  console.log('Kész. Minden reggel 7 körül megnézi, kell-e levelet küldeni.');
}
