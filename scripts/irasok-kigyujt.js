const fs = require('fs');

/* Kigyujti az index.html-bol az irasok adatait /tmp/articles.json-ba. */
const index = fs.readFileSync(__dirname + '/../index.html', 'utf8').split('\n');

function kivag(kezdes, zaras) {
  const a = index.findIndex(s => s.startsWith(kezdes));
  if (a < 0) throw new Error('Nem talalom: ' + kezdes);
  const b = index.findIndex((s, i) => i > a && s.trim() === zaras);
  if (b < 0) throw new Error('Nem talalom a zarast: ' + zaras);
  return index.slice(a, b + 1).join('\n');
}

const kod = kivag('const ARTICLES = [', '];').replace('const ARTICLES', 'var ARTICLES')
  + '\n' + kivag('ARTICLES.push(', ');')
  + '\n' + kivag('ARTICLES.unshift(', ');')
  + "\nfs.writeFileSync('/tmp/articles.json', JSON.stringify(ARTICLES.map(a => ({"
  + "id: a.id, tag: a.tag || '', title: a.title, teaser: a.teaser || '',"
  + "sub: a.sub || '', body: a.body || ''})), null, 1));"
  + "\nconsole.log(ARTICLES.length + ' iras kigyujtve');";

eval(kod);
