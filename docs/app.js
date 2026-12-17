/* Azeroth-Karte für WoW Forever – Gilde „Overgeared Underskilled“
   Läuft ohne Server: Daten kommen aus daten/karten.js und daten/orte.js (window.KARTEN, window.ORTE). */
(() => {
'use strict';
const K = window.KARTEN, O = window.ORTE;
const W = 1002, H = 668;
const $ = s => document.querySelector(s);
const karte = $('#karte'), welt = $('#welt');
const ebBild = $('#ebene-bild'), ebMarker = $('#ebene-marker'), ebLinien = $('#ebene-linien'), ebDeko = $('#ebene-deko');
const SVGNS = 'http://www.w3.org/2000/svg';

/* ---------------- Symbole ---------------- */
const SYM = {
  dungeon: c => `<svg viewBox="0 0 24 24"><path d="M4 21V10a8 8 0 0 1 16 0v11z" fill="#1b1610" stroke="${c}" stroke-width="2"/><path d="M8.5 21v-8a3.5 3.5 0 0 1 7 0v8" fill="${c}"/></svg>`,
  raid: c => `<svg viewBox="0 0 24 24"><path d="M12 2c5 0 8 3.4 8 7.6 0 2.6-1.2 4.3-2.8 5.3V19h-2.6v2h-5.2v-2H6.8v-4.1C5.2 13.9 4 12.2 4 9.6 4 5.4 7 2 12 2z" fill="#1b1610" stroke="${c}" stroke-width="1.8"/><circle cx="8.8" cy="10.5" r="2.1" fill="${c}"/><circle cx="15.2" cy="10.5" r="2.1" fill="${c}"/><path d="M11 14.5h2l-1 2z" fill="${c}"/></svg>`,
  komplex: c => SYM.raid(c),
  flug: c => `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#1b1610" stroke="${c}" stroke-width="2"/><path d="M5 12.5c3-.3 4.6-2.2 7-5 2.4 2.8 4 4.7 7 5-2.6.6-4.5 1.6-7 4.6-2.5-3-4.4-4-7-4.6z" fill="${c}"/></svg>`,
  boot: c => `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#1b1610" stroke="${c}" stroke-width="2"/><path d="M12 5.5v11M9 8h6M6.5 12.5c.5 3 2.8 4.5 5.5 4.5s5-1.5 5.5-4.5" fill="none" stroke="${c}" stroke-width="1.9" stroke-linecap="round"/><circle cx="12" cy="5.3" r="1.3" fill="${c}"/></svg>`,
  zeppelin: c => `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#1b1610" stroke="${c}" stroke-width="2"/><ellipse cx="12" cy="10" rx="6.5" ry="3.6" fill="${c}"/><path d="M10 14.5h4v2.2h-4z" fill="${c}"/></svg>`,
  bahn: c => `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#1b1610" stroke="${c}" stroke-width="2"/><rect x="7.5" y="6" width="9" height="9.5" rx="2" fill="${c}"/><path d="M8 18l2-2.5M16 18l-2-2.5" stroke="${c}" stroke-width="1.8"/><rect x="9" y="8" width="6" height="3" fill="#1b1610"/></svg>`,
  portal: c => `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#1b1610" stroke="${c}" stroke-width="2"/><path d="M12 6.5a5.5 5.5 0 1 1-5.2 7.3M12 9.3a2.7 2.7 0 1 1-2.6 3.6" fill="none" stroke="${c}" stroke-width="1.9" stroke-linecap="round"/></svg>`,
  geist: c => `<svg viewBox="0 0 24 24"><path d="M12 3a6 6 0 0 1 6 6v11l-2-1.6-2 1.6-2-1.6-2 1.6-2-1.6L6 20V9a6 6 0 0 1 6-6z" fill="${c}" stroke="#1b1610" stroke-width="1.2"/><circle cx="10" cy="9.5" r="1.1" fill="#1b1610"/><circle cx="14" cy="9.5" r="1.1" fill="#1b1610"/></svg>`,
  stadt: c => `<svg viewBox="0 0 24 24"><path d="M3 21V10h3V7h2v3h2V5h4v5h2V7h2v3h3v11h-7v-5h-4v5z" fill="${c}" stroke="#1b1610" stroke-width="1.2"/></svg>`,
  zone: c => `<svg viewBox="0 0 24 24"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z" fill="none" stroke="${c}" stroke-width="1.8"/><path d="M9 4v14M15 6v14" stroke="${c}" stroke-width="1.4"/></svg>`,
  ort: c => `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="5" fill="${c}" stroke="#1b1610" stroke-width="1.5"/></svg>`,
};
const FARBE = { allianz: '#4f8ff7', horde: '#e0413a', neutral: '#e8c45a', beide: '#e8c45a',
  dungeon: '#4fd1ff', raid: '#ff8c3a', boot: '#8fe3ff', zeppelin: '#ffb36b', bahn: '#d8d8d8', portal: '#d98cff', geist: '#cfefff' };

/* Ingame-Symbole aus dem Forever-Client als Medaillons (Auswahl Musterblatt 30.11.2026, Bilder: werkzeuge/hole_symbole.py).
   Dungeons/Raids zeigen ihr Bild aus der Dungeonsuche; Forever-eigene Instanzen ohne Client-Bild das allgemeine. */
const RING = { allianz: '#4f8ff7', horde: '#e0413a', neutral: '#e8c45a', beide: '#e8c45a', dungeon: '#e5c060', raid: '#ff7a2a',
  boot: '#e8eef5', zeppelin: '#ffb36b', bahn: '#e8eef5', portal: '#c27cff', geist: '#cfefff' };
const FZ = { allianz: '<img class="fz" src="bilder/allianz.png" alt="" draggable="false">', horde: '<img class="fz" src="bilder/horde.png" alt="" draggable="false">' };
FZ.neutral = FZ.allianz + FZ.horde;
const fzIcon = fr => fr === 'allianz' ? FZ.allianz : fr === 'horde' ? FZ.horde : (fr ? FZ.neutral : '');
const BILD = n => `bilder/symbole/${n}.webp`;
const med = (bild, ring, cls = '') => `<img class="med ${cls}" style="--ring:${ring}" src="${BILD(bild)}" alt="" draggable="false">`;
const LFG = { 'Ragefireabgrund': 'ragefirechasm', 'Die Todesminen': 'deadmines', 'Die Höhlen des Wehklagens': 'wailingcaverns',
  'Burg Shadowfang': 'shadowfangkeep', 'Blackfathom-Tiefe': 'blackfathomdeeps', 'Kral von Razorfen': 'razorfenkraul',
  'Gnomeregan': 'gnomeregan', 'Das Scharlachrote Kloster': 'scarletmonastery', 'Hügel von Razorfen': 'razorfendowns',
  'Uldaman': 'uldaman', 'Maraudon': 'maraudon', 'Versunkener Tempel': 'sunkentemple', 'Der Blackrock': 'blackrockdepths',
  'Düsterbruch (Nord)': 'diremaul', 'Düsterbruch (West)': 'diremaul', 'Düsterbruch (Ost)': 'diremaul', 'Scholomance': 'scholomance',
  'Stratholme': 'stratholme', 'Hyjalgipfel': 'hyjalpast' };
const STADTBILD = { Sturmwind: 'stadt-sturmwind', Ironforge: 'stadt-eisenschmiede', Darnassus: 'stadt-darnassus',
  Orgrimmar: 'stadt-orgrimmar', Undercity: 'stadt-unterstadt', 'Thunder Bluff': 'stadt-donnerfels' };
const MED = {
  flug: fr => fr === 'horde' ? med('windreiter', RING.horde) : fr === 'allianz' ? med('greif', RING.allianz) : med('flugmeister', RING.neutral, 'enthalten'),
  reise: r => {
    if (r.art === 'portal') { const ziel = Object.keys(STADTBILD).find(st => r.name.includes(st)); return med(ziel ? STADTBILD[ziel] : 'portal', RING.portal); }
    return med({ boot: 'anker', zeppelin: 'zeppelin', bahn: 'bahn' }[r.art], RING[r.art], r.art === 'zeppelin' ? 'enthalten' : '');
  },
  instanz: i => {
    const raid = i.typ !== 'dungeon', b = 'lfg-' + (LFG[i.name] || (raid ? 'raid' : 'dungeon')), grau = i.status ? ' grau' : '';
    return raid ? `<span class="raidmed">${med(b, RING.raid, 'gross' + grau)}<img class="schaedel" src="${BILD('schaedel')}" alt="" draggable="false"></span>`
      : med(b, RING.dungeon, grau.trim());
  },
  stadt: h => med(STADTBILD[h.name] || 'portal', RING[h.fraktion], 'gross'),
  geist: () => med('geist', RING.geist, 'klein'),
  gasthaus: fr => med('gasthaus', RING[fr]),
};

/* ---------------- Ebenen ---------------- */
const EBENEN = [
  { id: 'zonen', name: 'Zonen', sym: SYM.zone('#e8c45a') },
  { id: 'zonenlevel', name: 'Zonenlevel (Quests)', sym: '<svg viewBox="0 0 24 24"><text x="12" y="17" text-anchor="middle" font-size="13" font-weight="700" font-family="serif" fill="#e8c45a">1–60</text></svg>', hinweis: 'Stufen der Quests in der Zone, unter dem Zonennamen (Add-on-Daten)' },
  { id: 'hauptstaedte', name: 'Hauptstädte', get sym() { return med(Z.fraktion === 'horde' ? 'stadt-orgrimmar' : 'stadt-sturmwind', RING[Z.fraktion]); } },
  { id: 'siedlungen', name: 'Orte & Dörfer', sym: SYM.ort('#f5ead0'), hinweis: 'ab mittlerem Zoom' },
  { id: 'dungeons', name: 'Dungeons', sym: med('lfg-dungeon', RING.dungeon) },
  { id: 'raids', name: 'Raids', sym: med('lfg-raid', RING.raid) },
  // Flugpunkte und -routen in der Farbe der gewählten Fraktion (Allianz blau, Horde rot)
  { id: 'flugpunkte', name: 'Flugpunkte', get sym() { return MED.flug(Z.fraktion); } },
  { id: 'flugrouten', name: 'Flugrouten', get sym() { return `<svg viewBox="0 0 24 24"><path d="M3 18C8 6 16 6 21 10" fill="none" stroke="${FARBE[Z.fraktion]}" stroke-width="2.2" stroke-dasharray="5 4"/></svg>`; } },
  { id: 'schiffe', name: 'Schiffe, Zeppeline & Bahn', get sym() { return Z.fraktion === 'horde' ? med('zeppelin', RING.zeppelin, 'enthalten') : med('anker', RING.boot); } },
  { id: 'portale', name: 'Portale', sym: med('portal', RING.portal) },
  { id: 'gasthaeuser', name: 'Gasthäuser', get sym() { return MED.gasthaus(Z.fraktion); }, hinweis: 'ab mittlerem Zoom' },
  { id: 'geistheiler', name: 'Geistheiler', sym: med('geist', RING.geist), hinweis: 'ab nahem Zoom' },
  { id: 'eigene', name: 'Eigene Markierungen', sym: '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 1 7 7c0 5-7 13-7 13S5 14 5 9a7 7 0 0 1 7-7z" fill="#e0413a" stroke="#1b1610" stroke-width="1.4"/><circle cx="12" cy="9" r="2.6" fill="#fff"/></svg>' },
];
const PRESETS = {
  uebersicht: ['zonen', 'zonenlevel', 'hauptstaedte', 'eigene'],
  // Standard = Poster (Beschluss 30.11.2026): ohne Flugrouten, Geistheiler, kleine Orte, eigene Markierungen (zuschaltbar)
  normal: ['zonen', 'zonenlevel', 'hauptstaedte', 'dungeons', 'raids', 'flugpunkte', 'schiffe', 'portale'],
  reisen: ['zonen', 'zonenlevel', 'hauptstaedte', 'flugpunkte', 'flugrouten', 'schiffe', 'portale', 'eigene'],
  alles: EBENEN.map(e => e.id),
};

/* ---------------- Zustand ---------------- */
/* Wählbare Designs. Beschluss 30.11.2026: vorerst nur Gemälde; die übrigen (ingame, holz, pergament, nacht, holzfoto)
   bleiben im Code und in den Dateien, sind aber samt Knöpfen ausgeblendet. Zum Wiedereinblenden hier eintragen. */
const DESIGNS_AKTIV = ['gemaelde'];   // 'holzkarte' seit 13.12.2026 ausgeblendet (veraltete Gravuren); Dateien bleiben (werkzeuge/stil_holzkarte.py)
const zonenStufen = () => Z.ebenen.has('zonenlevel');   // Filter „Zonenlevel“ (seit 17.12.2026; vorher fest ausgeblendet)
const Z = { s: 1, tx: 0, ty: 0, design: DESIGNS_AKTIV[0], fraktion: 'allianz', ebenen: new Set(PRESETS.normal), preset: 'normal' };
const MARK = { liste: [], geteilt: [] };   // eigene (gespeichert) und per Link geteilte Markierungen
let elemente = [];   // {el, ebene, fraktion, minS, maxS, eintrag}
const fit = () => Math.min(karte.clientWidth / W, karte.clientHeight / H);
const sMin = () => fit() * 0.8, sMax = 48;

/* ---------------- Hilfen ---------------- */
const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const norm = t => String(t).toLowerCase().replace(/ä/g, 'a').replace(/ö/g, 'o').replace(/ü/g, 'u').replace(/ß/g, 'ss').normalize('NFD').replace(/[̀-ͯ]/g, '');
const stufeTxt = st => !st ? '' : (st[0] === st[1] || !st[1]) ? `${st[0]}${st[1] ? '' : '+'}` : `${st[0]}–${st[1]}`;
const fraktionName = { allianz: 'Allianz', horde: 'Horde', neutral: 'Neutral', umkaempft: 'Umkämpft', beide: 'Beide' };
function beziehung(fr) {
  if (fr === 'umkaempft' || fr === 'neutral' || !fr) return 'umk';
  return fr === Z.fraktion ? 'freund' : 'feind';
}
const sichtbarFuerFraktion = fr => !fr || fr === 'neutral' || fr === 'beide' || fr === Z.fraktion;

/* ---------------- Bilder je Design ---------------- */
function bild(src, rect, extra = '') {
  const im = new Image();
  im.src = src; im.alt = ''; im.decoding = 'async'; im.draggable = false;
  Object.assign(im.style, { left: rect[0] + 'px', top: rect[1] + 'px', width: rect[2] + 'px', height: rect[3] + 'px' });
  if (extra) im.className = extra;
  return im;
}
function baueBilder() {
  ebBild.innerHTML = '';
  if (Z.design === 'ingame') {
    ebBild.append(bild(K.basis.bild, [0, 0, W, H]));
    K.kontinente.forEach(k => ebBild.append(bild(k.bild, k.rect)));
    K.zonen.forEach(z => ebBild.append(bild(z.bild, z.rect)));
    K.staedte.forEach(s => ebBild.append(bild(s.bild, s.rect, 'stadtkarte')));
  } else {
    ebBild.append(bild(`karten/design_${Z.design}.webp`, [0, 0, W, H]));
  }
  kachelnDa = new Set();
  baueDeko();
  ladeKacheln();
}

/* Designs in Stufen: Übersicht (3 Pixel je Kartenpixel), Stufen 8/16 (online, daten/stufen.js) und höhere
   Stufen nur lokal (daten/hd.js setzt window.HD = { holz: [32], … }). Kacheln 1002 x 668 im Raster S x S (werkzeuge/stile.py);
   geladen wird nur, was zu sehen ist. */
const STUFEN = window.STUFEN || {}, HD = window.HD || {};
let kachelnDa = new Set();
function waehleStufe(bedarf) {
  const stufen = [...new Set([8].concat(STUFEN[Z.design] || [], HD[Z.design] || []))].sort((a, b) => a - b);
  return stufen.filter(s => s <= Math.max(8, bedarf * 1.25)).pop();
}
function ladeKacheln(bereich = null, bedarf = null) {
  if (Z.design === 'ingame') return [];
  const bedarfFix = !!bereich;
  if (!bereich) {
    bedarf = Z.s * (window.devicePixelRatio || 1);
    if (bedarf < 2.6) { stufenAufraeumen(); return []; }
    bereich = [-Z.tx / Z.s, -Z.ty / Z.s, karte.clientWidth / Z.s, karte.clientHeight / Z.s];
  }
  const S = waehleStufe(bedarf), KW = W / S, KH = H / S, neu = [];
  const s0 = Math.max(0, Math.floor(bereich[0] / KW)), s1 = Math.min(S - 1, Math.floor((bereich[0] + bereich[2]) / KW));
  const z0 = Math.max(0, Math.floor(bereich[1] / KH)), z1 = Math.min(S - 1, Math.floor((bereich[1] + bereich[3]) / KH));
  for (let z = z0; z <= z1; z++) for (let sp = s0; sp <= s1; sp++) {
    const k = `${S}/${sp}_${z}`;
    if (kachelnDa.has(k)) continue;
    kachelnDa.add(k);
    const im = bild(`karten/design_${Z.design}/${k}.webp`, [sp * KW, z * KH, KW + 0.04, KH + 0.04], 'kachel');  // minimal überlappen gegen Haarlinien
    im.style.zIndex = S; im.dataset.stufe = S; im.dataset.r = [sp * KW, z * KH, KW, KH].join(',');
    im.onload = () => stufenAufraeumen();
    ebBild.append(im); neu.push(im);
  }
  if (!bedarfFix) stufenAufraeumen();
  return neu;
}
/* Gröbere Ebenen ausblenden, sobald die aktuelle Stufe den sichtbaren Bereich vollständig abdeckt
   (stark hochskalierte Großbilder lassen manche Browser leer). Beim Herauszoomen wieder einblenden. */
let aktStufe = 0;
function stufenAufraeumen() {
  if (Z.design === 'ingame') return;
  const bedarf = Z.s * (window.devicePixelRatio || 1);
  const S = bedarf < 2.6 ? 0 : waehleStufe(bedarf);
  const v = [-Z.tx / Z.s, -Z.ty / Z.s, karte.clientWidth / Z.s, karte.clientHeight / Z.s];
  const schneidet = r => r[0] < v[0] + v[2] && r[0] + r[2] > v[0] && r[1] < v[1] + v[3] && r[1] + r[3] > v[1];
  let vollstaendig = S > 0;
  for (const im of ebBild.querySelectorAll('img.kachel')) {
    if (+im.dataset.stufe === S && schneidet(im.dataset.r.split(',').map(Number)) && !(im.complete && im.naturalWidth)) vollstaendig = false;
  }
  for (const im of ebBild.querySelectorAll('img')) {
    const st = im.classList.contains('kachel') ? +im.dataset.stufe : 0;
    im.style.display = (st < S && vollstaendig) || st > S ? 'none' : '';
  }
}

/* Dekoration (Holzkarte): Rahmen mit Knotenecken, Titel, Kompass, Mahlstrom (nur Zeichnung), Wappen */
function baueDeko() {
  ebDeko.innerHTML = '';
  if (Z.design === 'gemaelde') {   // nur Meeresnamen, gemalt-dezent
    const m = (x, y, t, r = 0) => `<text x="${x}" y="${y}" transform="rotate(${r} ${x} ${y})" text-anchor="middle" font-family="WoW Titel, Marcellus" font-style="italic" font-size="12" letter-spacing="2.5" fill="#d6e6ee" opacity=".72" style="paint-order:stroke" stroke="#0a1a2a" stroke-width="2.5" stroke-opacity=".45">${t}</text>`;
    // Gildenname oben mittig im Meer, im Stil der Kopfzeile (Wunsch 01.12.2026)
    const gilde = `<defs><linearGradient id="gilde-gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4cf"/><stop offset=".55" stop-color="#e9c46a"/><stop offset="1" stop-color="#a8772b"/></linearGradient></defs>
      <text x="501" y="50" text-anchor="middle" font-family="Cinzel Decorative, Cinzel, serif" font-weight="700" font-size="32" letter-spacing="1" fill="url(#gilde-gold) #e9c46a" style="paint-order:stroke" stroke="#0a0805" stroke-width="3" stroke-opacity=".7">Overgeared Underskilled</text>`;
    ebDeko.innerHTML = gilde + m(500, 520, 'Das große Meer') + m(62, 330, 'Das verhüllte Meer', -80) + m(955, 330, 'Das Verbotene Meer', 80) + m(500, 628, 'Die südlichen Meere');   // Schreibweise wie im Client; den Mahlstrom kennt der Client nur als Zeichnung, nicht als Namen (Beschluss 09.12.2026)
    return;
  }
  if (Z.design !== 'holz' && Z.design !== 'pergament') return;
  const holz = Z.design === 'holz';
  const hell = holz ? '#ead7b0' : '#6b4a26', dunkel = holz ? '#4a2c14' : '#3b2412';
  const knoten = (x, y, sx, sy) => {
    let d = '';
    for (const [a, b, c] of [[0, 0, 70], [10, 10, 50], [20, 20, 30], [30, 30, 10]]) {
      d += `M${a} ${b}h${c}v${c}h-${c}z`;
    }
    d += 'M0 35h70M35 0v70M15 55h40M55 15v40';
    return `<g transform="translate(${x} ${y}) scale(${sx} ${sy})"><path d="${d}" fill="none" stroke="${dunkel}" stroke-width="7"/><path d="${d}" fill="none" stroke="${hell}" stroke-width="4"/></g>`;
  };
  let s = `<rect x="6" y="6" width="${W - 12}" height="${H - 12}" fill="none" stroke="${dunkel}" stroke-width="6"/>
    <rect x="6" y="6" width="${W - 12}" height="${H - 12}" fill="none" stroke="${hell}" stroke-width="3"/>
    <rect x="16" y="16" width="${W - 32}" height="${H - 32}" fill="none" stroke="${hell}" stroke-width="1.2" opacity=".8"/>`;
  s += knoten(10, 10, 1, 1) + knoten(W - 10, 10, -1, 1) + knoten(10, H - 10, 1, -1) + knoten(W - 10, H - 10, -1, -1);
  // Mahlstrom
  let spirale = '';
  for (let i = 0; i < 5; i++) {
    const r0 = 6 + i * 9;
    spirale += `<path d="M${500 + r0} 335 A${r0} ${r0 * 0.8} 0 1 1 ${500 - r0 * 0.6} ${335 - r0 * 0.5}" fill="none" stroke="${holz ? '#9b1c1c' : '#7a2a18'}" stroke-width="${holz ? 5 - i * 0.6 : 2}" stroke-linecap="round" opacity="${holz ? 0.9 : 0.6}"/>`;
  }
  s += `<g>${spirale}</g>`;   // ohne Namen wie im Client
  // Kompassrose
  s += `<g transform="translate(430 110)"><circle r="26" fill="${holz ? '#d9c39a' : 'none'}" stroke="${dunkel}" stroke-width="2"/>
    <path d="M0-34 6-6 34 0 6 6 0 34-6 6-34 0-6-6z" fill="${dunkel}"/><path d="M0-34 6-6 0 0zM34 0 6 6 0 0zM0 34-6 6 0 0zM-34 0-6-6 0 0z" fill="${hell}"/>
    <text y="-38" text-anchor="middle" font-family="Cinzel" font-size="10" fill="${holz ? '#ead7b0' : dunkel}">N</text></g>`;
  // Titelplakette
  s += `<g transform="translate(501 34)"><rect x="-90" y="-17" width="180" height="34" rx="6" fill="${holz ? '#d8bf92' : '#e6d2a4'}" stroke="${dunkel}" stroke-width="2.5"/>
    <text y="9" text-anchor="middle" font-family="${holz ? 'Uncial Antiqua' : 'Cinzel Decorative'}" font-weight="${holz ? 400 : 700}" font-size="24" fill="${dunkel}" letter-spacing="3">AZEROTH</text></g>`;
  // Meere
  const meer = (x, y, t, r = 0) => `<text x="${x}" y="${y}" transform="rotate(${r} ${x} ${y})" text-anchor="middle" font-family="${holz ? 'Uncial Antiqua' : 'Cinzel'}" font-size="${holz ? 14 : 12}" letter-spacing="${holz ? 2 : 3}" fill="${holz ? '#174451' : '#6b4a26'}" opacity="${holz ? 0.8 : 0.85}">${t}</text>`;
  s += (holz ? meer(470, 470, 'Das große Meer') + meer(70, 330, 'Das verhüllte Meer', -80) + meer(950, 330, 'Das Verbotene Meer', 80) + meer(500, 625, 'Die südlichen Meere') : meer(470, 455, 'DAS GROSSE MEER') + meer(70, 330, 'DAS VERHÜLLTE MEER', -80) + meer(950, 330, 'DAS VERBOTENE MEER', 80) + meer(500, 625, 'DIE SÜDLICHEN MEERE'));
  // Wappen
  s += `<image href="bilder/horde.png" x="372" y="520" width="58" height="92" opacity="${holz ? 0.95 : 0.6}" style="filter:sepia(1) saturate(.6) brightness(.9)"/>
    <image href="bilder/allianz.png" x="860" y="535" width="66" height="84" opacity="${holz ? 0.95 : 0.6}" style="filter:sepia(1) saturate(.6) brightness(.9)"/>`;
  ebDeko.innerHTML = s;
}

/* ---------------- Marker ---------------- */
function mk(cls, pos, html, ebene, opts = {}) {
  const el = document.createElement('div');
  el.className = cls;
  el.style.left = pos[0] + 'px'; el.style.top = pos[1] + 'px';
  el.innerHTML = html;
  ebMarker.append(el);
  const e = { el, pos, ebene, fraktion: opts.fraktion, minS: opts.minS || 0, maxS: opts.maxS || Infinity, eintrag: opts.eintrag, nameAb: opts.nameAb };
  if (opts.eintrag) el.addEventListener('click', ev => { ev.stopPropagation(); zeigeInfo(opts.eintrag); });
  elemente.push(e);
  return e;
}

const gasthausName = g => g.ort && g.ort !== g.zone ? g.ort : g.name;
function baueMarker() {
  ebMarker.innerHTML = ''; elemente = [];
  // Siedlungen
  O.siedlungen.forEach(o => mk('ort' + (o.gross ? ' gross' : ''), o.pos, esc(o.name), 'siedlungen', { minS: o.gross ? 3.2 : 5.5 }));
  // Geistheiler
  O.geistheiler.forEach(g => mk('mk klein', g.pos, MED.geist(), 'geistheiler', { minS: 6, eintrag: { art: 'geist', name: 'Geistheiler', zone: g.zone, pos: g.pos, quelle: g.quelle } }));
  // Gasthäuser (Name: Ort, in Hauptstädten und ohne Ort der Gastwirt)
  (O.gasthaeuser || []).forEach(g => mk('mk gasthaus', g.pos, MED.gasthaus(g.fraktion) + `<span class="nm">${esc(gasthausName(g))}</span>`, 'gasthaeuser',
    { fraktion: g.fraktion, eintrag: { art: 'gasthaus', ...g }, nameAb: 5, minS: 1.7 }));
  // Flugpunkte
  O.flugpunkte.forEach(f => mk('mk flug', f.pos, MED.flug(f.fraktion) + `<span class="nm">${esc(f.name.split(',')[0])}</span>`, 'flugpunkte',
    { fraktion: f.fraktion, eintrag: { art: 'flug', ...f }, nameAb: 4, minS: 1.7 }));
  // Reisen
  O.reisen.forEach(r => mk('mk reise', r.pos, MED.reise(r) + `<span class="nm">${esc(r.name.split(',')[0])}</span>`,   // kurz: „Boot nach Auberdine“, voll in der Infotafel r.art === 'portal' ? 'portale' : 'schiffe',
    { fraktion: r.fraktion, eintrag: { ...r, art2: r.art, art: 'reise' }, nameAb: 6 }));
  // Instanzen
  O.instanzen.forEach(i => {
    if (!i.pos) return;
    const typ = i.typ === 'komplex' ? 'raid' : i.typ;
    const ebene = i.typ === 'dungeon' ? 'dungeons' : i.typ === 'raid' ? 'raids' : 'komplex';
    const st = stufeTxt(i.stufe);
    mk('mk ' + typ + (i.ungefaehr ? ' ungefaehr' : ''), i.pos, MED.instanz(i) +
      `<span class="nm">${esc(i.name)}${st ? ' · ' + st : ''}</span>`, ebene, { fraktion: i.fraktion, eintrag: { art: 'instanz', ...i }, nameAb: 2.2 });
  });
  // Hauptstädte
  O.hauptstaedte.forEach(h => mk('hs', h.pos, MED.stadt(h) + `<span class="nm">${esc(h.name)}</span>`, 'hauptstaedte',
    { eintrag: { art: 'stadt', ...h }, maxS: 14 }));
  // Eigene und geteilte Markierungen
  MARK.liste.forEach(m => mk('mk eigen', m.pos, MSYM[m.sym](MFARBE[m.farbe]) + `<span class="nm">${esc(m.name)}</span>`, 'eigene',
    { eintrag: { art: 'eigen', id: m.id } }));
  MARK.geteilt.forEach((m, i) => mk('mk eigen geteilt', m.pos, MSYM[m.sym](MFARBE[m.farbe]) + `<span class="nm">${esc(m.name)}</span>`, 'eigene',
    { eintrag: { art: 'geteilt', i } }));
  // Zonen-Beschriftung
  O.zonen.forEach(z => {
    const st = zonenStufen() && z.stufe ? stufeTxt(z.stufe) : '';
    const e = mk('zl', z.label, `<div class="zn">${fzIcon(z.fraktion)}${esc(z.name)}${z.neu ? '<span class="neu">NEU</span>' : ''}</div><div class="zs">${st}</div>${z.schematisch ? '<div class="zs zh">eigene Karte · Lage schematisch</div>' : ''}`, 'zonen',
      { eintrag: { art: 'zone', ...z }, maxS: 18 });
    e.zone = z;
    e.zoneB = K.zonen.find(k => k.id === z.id).rect[2];
  });
}

/* ---------------- Linien ---------------- */
/* Rundet Knicke ab: Schiffslinie in gleichmäßige Schritte teilen, mehrfach mitteln (größerer Kurvenradius), Anfang und Ende bleiben stehen,
   die Verschiebung klingt zu den Enden hin ab. */
function weich(p, schritt = 4, fenster = 6, runden = 3) {
  if (p.length < 3) return p;
  const q = [p[0]];
  let rest = 0;
  for (let i = 1; i < p.length; i++) {
    const a = p[i - 1], b = p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    for (let t = schritt - rest; t <= l; t += schritt) q.push([a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l]);
    rest = (rest + l) % schritt;
  }
  q.push(p[p.length - 1]);
  let r = q;
  for (let k = 0; k < runden; k++) {
    r = r.map((pt, i) => {
      const w = Math.min(fenster, i, r.length - 1 - i);
      if (w < 1) return pt;
      let x = 0, y = 0;
      for (let j = i - w; j <= i + w; j++) { x += r[j][0]; y += r[j][1]; }
      return [x / (2 * w + 1), y / (2 * w + 1)];
    });
  }
  return r.filter((_, i) => i % 2 === 0 || i === r.length - 1);
}
function pfad(pts) { return 'M' + pts.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('L'); }
/* Weiche Kurve durch alle Punkte (Catmull-Rom als kubische Bézier-Stücke). Die Stützpunkte liegen höchstens ein Drittel
   des Abschnitts vom Punkt entfernt: Wo dichte Spielknoten am Anleger auf lange Ladebildschirm-Abschnitte treffen,
   schwingt die Kurve sonst über (Zacken, Schleifen). */
function glatt(p) {
  const kappe = (x, y, max) => { const l = Math.hypot(x, y); return l > max ? [x * max / l, y * max / l] : [x, y]; };
  let d = `M${p[0][0]} ${p[0][1]}`;
  for (let i = 0; i < p.length - 1; i++) {
    const a = p[Math.max(i - 1, 0)], b = p[i], c = p[i + 1], e = p[Math.min(i + 2, p.length - 1)];
    const max = Math.hypot(c[0] - b[0], c[1] - b[1]) / 3;
    const t1 = kappe((c[0] - a[0]) / 6, (c[1] - a[1]) / 6, max), t2 = kappe((e[0] - b[0]) / 6, (e[1] - b[1]) / 6, max);
    d += `C${(b[0] + t1[0]).toFixed(1)} ${(b[1] + t1[1]).toFixed(1)} ${(c[0] - t2[0]).toFixed(1)} ${(c[1] - t2[1]).toFixed(1)} ${c[0]} ${c[1]}`;
  }
  return d;
}
/* Alle Routen liegen in einer Gruppe mit Maske: Unter Namen (Zonen, Städte, Orte, Symbolnamen) setzen die Linien aus.
   Flugrouten zuerst (unten, dezent), darüber Schiff/Zeppelin/Bahn/Portal. */
const MASKE_ID = 'namen-maske';
function baueLinien() {
  let s = '';
  if (Z.ebenen.has('flugrouten')) {
    const r = O.flugrouten.filter(f => sichtbarFuerFraktion(f.fraktion)).map(f => ({ ...f, d: pfad(f.linie) }));
    s += r.map(f => `<path class="flug f-${f.fraktion} unterlage" d="${f.d}"/>`).join('') +
         r.map(f => `<path class="flug f-${f.fraktion}" d="${f.d}"/>`).join('');
  }
  for (const l of O.reiselinien) {
    const eb = l.art === 'portal' ? 'portale' : 'schiffe';
    if (!Z.ebenen.has(eb) || !sichtbarFuerFraktion(l.fraktion)) continue;
    let d;
    if (l.linie.length > 2) d = glatt(weich(l.linie));   // Fahrweg aus dem Client (baue_daten.py: setze_fahrwege)
    else {
      const [a, b] = l.linie, mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1];
      d = `M${a[0]} ${a[1]}Q${mx - dy * 0.15} ${my + dx * 0.15} ${b[0]} ${b[1]}`;
    }
    s += `<path class="${l.art} unterlage" d="${d}"/><path class="${l.art}" d="${d}"><title>${esc(l.name)}</title></path>`;
  }
  ebLinien.innerHTML = `<defs><mask id="${MASKE_ID}" maskUnits="userSpaceOnUse" x="${-W}" y="${-H}" width="${3 * W}" height="${3 * H}">` +
    `<rect x="${-W}" y="${-H}" width="${3 * W}" height="${3 * H}" fill="#fff"/><g class="loecher"></g></mask></defs>` +
    `<g mask="url(#${MASKE_ID})">${s}</g>`;
  fuelleMaske(ebLinien, namenRechtecke(invFuer(Z.s)));
}
/* Zoomregel für Symbole und Schrift (Beschluss 30.11.2026, wie bei den Routen): Die Größe hängt an der Karte und wächst
   beim Zoomen mit. Faktor k = Anzeigegröße / CSS-Grundgröße = SYM_A · Zoom, am Bildschirm begrenzt auf SYM_MIN … SYM_MAX.
   SYM_A ist auf A0 quer ausgelegt: 1 CSS-px Grundgröße ≈ 0,26 mm (Dungeon-Medaillon 46 px ≈ 12 mm).
   invFuer(s) = k / s = Kartenpixel je CSS-px Grundgröße (→ --inv). */
const SYM_A = 0.22, SYM_MIN = 0.5, SYM_MAX = 1.5;
const symFaktor = s => Math.min(SYM_MAX, Math.max(SYM_MIN, SYM_A * s));
const invFuer = s => symFaktor(s) / s;
/* Rechtecke aller sichtbaren Namen in Kartenpixeln. Rechnet mit den ungedrehten Maßen (offsetWidth …) und der
   Marker-Transformation scale(inv) translate(-50%, -50%), damit es auch für den Druck (anderes inv) stimmt. */
function namenRechtecke(inv) {
  const r = [], rand = 2;
  for (const e of elemente) {
    const el = e.el;
    if (el.style.display === 'none' || !el.offsetWidth) continue;
    const w = el.offsetWidth, h = el.offsetHeight;
    let x, y, bw, bh;
    if (el.classList.contains('mk')) {
      const nm = el.querySelector('.nm');
      if (!nm || !nm.offsetWidth) continue;
      x = nm.offsetLeft - w / 2 + (e.ox || 0); y = nm.offsetTop - h / 2 + (e.oy || 0); bw = nm.offsetWidth; bh = nm.offsetHeight;
    } else { x = -w / 2 + (e.dx || 0); y = -h / 2 + (e.dy || 0); bw = w; bh = h; }
    r.push([e.pos[0] + (x - rand) * inv, e.pos[1] + (y - rand) * inv, (bw + 2 * rand) * inv, (bh + 2 * rand) * inv]);
  }
  return r;
}
function fuelleMaske(svg, rechtecke) {
  const g = svg.querySelector('mask .loecher');
  if (g) g.innerHTML = rechtecke.map(([x, y, w, h]) =>
    `<rect x="${x.toFixed(2)}" y="${y.toFixed(2)}" width="${w.toFixed(2)}" height="${h.toFixed(2)}" rx="${(h / 3).toFixed(2)}" fill="#000"/>`).join('');
}

/* ---------------- Entzerren (Schritt d, 01.12.2026) ----------------
   Nichts darf sich überlappen. Platziert wird nach Wichtigkeit: Hauptstädte und eigene Markierungen, Zonennamen
   (weichen nach oben/unten/seitlich aus), Raids und Dungeons, Reisen, Flugpunkte, Geistheiler, zuletzt Orte.
   Symbol und Name sind eine Einheit; der Name probiert unten → rechts → links → oben. Passt das nicht am echten Ort,
   rückt das Symbol auf Ringen zur Seite und bekommt eine Führungslinie zum echten Ort. Nur wenn gar nichts passt,
   fällt der Name (oder das Symbol) weg. Alles in CSS-Grundpixeln, umgerechnet mit inv. */
function prioritaet(el) {
  const c = el.classList;
  if (c.contains('hs')) return 100; if (c.contains('eigen')) return 95; if (c.contains('raid')) return 90;
  if (c.contains('dungeon')) return 80; if (c.contains('zl')) return 70; if (c.contains('reise')) return 60;
  if (c.contains('flug')) return 50; if (c.contains('gasthaus')) return 40; if (c.contains('ort')) return c.contains('gross') ? 25 : 20; return 30;
}
function entzerre(inv) {
  const liste = [];
  for (const e of elemente) {                       // zurücksetzen (Schreibphase)
    const el = e.el;
    e.dx = e.dy = e.ox = e.oy = 0; e.verdeckt = false; el.removeAttribute('data-verdeckt');
    el.style.removeProperty('--dx'); el.style.removeProperty('--dy'); el.style.removeProperty('--ox'); el.style.removeProperty('--oy');
    el.querySelector(':scope > .leiter')?.remove();
    const nm = el.classList.contains('mk') && el.querySelector('.nm');
    if (nm) { nm.style.left = ''; nm.style.top = ''; nm.style.margin = ''; nm.classList.remove('weg'); }
    if (el.style.display !== 'none') liste.push(e);
  }
  for (const e of liste) {                          // messen (eine Lesephase)
    const el = e.el, nm = el.classList.contains('mk') && el.querySelector('.nm');
    e.mw = el.offsetWidth; e.mh = el.offsetHeight; e.prio = prioritaet(el);
    e.nw = nm && nm.offsetWidth ? nm.offsetWidth : 0; e.nh = e.nw ? nm.offsetHeight : 0;
  }
  const platz = [], rand = 1.5;
  const rechteck = (e, x, y, w, h) => [e.pos[0] + (x + e.ox - rand) * inv, e.pos[1] + (y + e.oy - rand) * inv, (w + 2 * rand) * inv, (h + 2 * rand) * inv];
  const frei = r => !platz.some(p => r[0] < p[0] + p[2] && r[0] + r[2] > p[0] && r[1] < p[1] + p[3] && r[1] + r[3] > p[1]);
  // Symbol setzen. Kein Platz am Ort → auf Ringen um den Ort ausweichen (Führungslinie zum echten Ort), sonst verbergen.
  // Orte (reiner Text) und Hauptstädte weichen nicht aus.
  const RICHTUNG = [0, 180, 90, 270, 45, 135, 225, 315].map(g => [Math.cos(g * Math.PI / 180), Math.sin(g * Math.PI / 180)]);
  const name = e => {                               // Namen neben das (ggf. verschobene) Symbol setzen; true = Platz gefunden
    if (!e.nw) return true;
    const g = 3, w = e.mw, h = e.mh, nw = e.nw, nh = e.nh;
    for (const [x, y] of [[-nw / 2, h / 2 + g], [w / 2 + g, -nh / 2], [-w / 2 - g - nw, -nh / 2], [-nw / 2, -h / 2 - g - nh]]) {
      const r = rechteck(e, x, y, nw, nh);
      if (frei(r)) { platz.push(r); e.nx = w / 2 + x; e.ny = h / 2 + y; return true; }
    }
    return false;
  };
  // Symbol und Name als Einheit: erste Position, an der beide passen; sonst erste, an der das Symbol passt (ohne Namen).
  const symbol = e => {
    const D = Math.max(e.mw, e.mh), weicht = e.el.classList.contains('mk');
    const kandidaten = [[0, 0]];
    if (weicht) for (const f of [1.05, 1.5, 2.1, 2.8, 3.6, 4.6, 5.8]) for (const [cx, cy] of RICHTUNG) kandidaten.push([cx * f * D, cy * f * D]);
    let notfall = null;
    for (const [ox, oy] of kandidaten) {
      e.ox = ox; e.oy = oy;
      const r = rechteck(e, -e.mw / 2, -e.mh / 2, e.mw, e.mh);
      if (!frei(r)) continue;
      platz.push(r);
      if (name(e)) return true;
      platz.pop();
      if (!notfall) notfall = [ox, oy, r];
    }
    if (notfall) { [e.ox, e.oy] = notfall; platz.push(notfall[2]); e.nameWeg = true; return true; }
    e.ox = e.oy = 0; e.verdeckt = true; return false;
  };
  const zone = e => {                               // Zonenname: nach oben/unten, dann auch seitlich ausweichen
    for (const fx of [0, -0.35, 0.35]) for (const fy of [0, -0.7, 0.7, -1.3, 1.3, -1.9, 1.9]) {
      const dx = fx * e.mw, dy = fy * e.mh, r = rechteck(e, -e.mw / 2 + dx, -e.mh / 2 + dy, e.mw, e.mh);
      if (frei(r)) { platz.push(r); e.dx = dx; e.dy = dy; return; }
    }
    e.verdeckt = true;
  };
  liste.forEach(e => { e.nameWeg = false; e.nx = e.ny = null; });
  const nach = (min, max) => liste.filter(e => e.prio >= min && e.prio <= max).sort((a, b) => b.prio - a.prio);
  nach(95, 100).forEach(symbol);                    // Hauptstädte, eigene Markierungen
  nach(70, 70).sort((a, b) => b.zoneB - a.zoneB).forEach(zone);   // Zonennamen, große Zonen zuerst (vor den Instanzen: die können mit Führungslinie ausweichen)
  nach(80, 90).forEach(symbol);                     // Raids, Dungeons (je mit Namen)
  nach(30, 60).forEach(symbol);                     // Reisen, Flugpunkte, Geistheiler (je mit Namen)
  nach(20, 25).forEach(symbol);                     // Orte (Text als Kasten, weichen nicht aus)
  for (const e of liste) {                          // schreiben
    const el = e.el, nm = el.classList.contains('mk') && el.querySelector('.nm');
    if (e.verdeckt) { el.style.display = 'none'; el.setAttribute('data-verdeckt', ''); continue; }   // Attribut: zum Prüfen
    if (e.dx) el.style.setProperty('--dx', e.dx.toFixed(1) + 'px');
    if (e.dy) el.style.setProperty('--dy', e.dy.toFixed(1) + 'px');
    if (e.ox || e.oy) {                             // ausgewichenes Symbol: verschieben, Führungslinie zum echten Ort
      el.style.setProperty('--ox', e.ox.toFixed(1) + 'px'); el.style.setProperty('--oy', e.oy.toFixed(1) + 'px');
      const L = Math.hypot(e.ox, e.oy), r0 = Math.max(e.mw, e.mh) / 2, fx = -e.ox / L, fy = -e.oy / L;
      el.insertAdjacentHTML('afterbegin', `<svg class="leiter" width="0" height="0"><line x1="${(fx * r0).toFixed(1)}" y1="${(fy * r0).toFixed(1)}" x2="${(-e.ox).toFixed(1)}" y2="${(-e.oy).toFixed(1)}"/><circle cx="${(-e.ox).toFixed(1)}" cy="${(-e.oy).toFixed(1)}" r="3.5"/></svg>`);
    }
    if (nm && e.nameWeg) nm.classList.add('weg');
    else if (nm && e.nx != null) { nm.style.left = e.nx + 'px'; nm.style.top = e.ny + 'px'; nm.style.margin = '0'; }
  }
}

/* ---------------- Sichtbarkeit ---------------- */
// Zonenname ab Zonenbreite (Kartenpixel) × Zoom > ZONENNAME_PX. Bis 08.12.2026: 90 – kleine Zonen wie Shen'dralas erst ab Zoom ≈ 2.
const ZONENNAME_PX = 45;
function aktualisiereSichtbarkeit(druck = false, inv = invFuer(Z.s)) {   // druck: alle Namen zeigen (Poster: jedes Symbol mit Namen)
  const s = Z.s;
  for (const e of elemente) {
    let an = (e.ebene === 'komplex' ? (Z.ebenen.has('dungeons') || Z.ebenen.has('raids')) : Z.ebenen.has(e.ebene))
      && s >= e.minS && s <= e.maxS;
    if (an && e.fraktion && (e.ebene === 'flugpunkte' || e.ebene === 'schiffe' || e.ebene === 'portale' || e.ebene === 'gasthaeuser')) an = sichtbarFuerFraktion(e.fraktion);
    e.el.style.display = an ? '' : 'none';
    if (an && e.nameAb) e.el.classList.toggle('ohne-name', !druck && s < e.nameAb);
    if (an && e.zoneB) an = e.zoneB * s > ZONENNAME_PX;  // Zonenname erst, wenn die Zone groß genug ist
    if (e.zone) { e.el.className = 'zl ' + beziehung(e.zone.fraktion); e.el.style.display = an ? '' : 'none'; }
  }
  document.querySelectorAll('.stadtkarte').forEach(im => { im.style.opacity = Math.max(0, Math.min(1, (s - 10) / 4)); });
  entzerre(inv);
  fuelleMaske(ebLinien, namenRechtecke(inv));
}

/* ---------------- Ansicht ---------------- */
function begrenze() {
  const vw = karte.clientWidth, vh = karte.clientHeight, w = W * Z.s, h = H * Z.s, rand = 80;
  Z.tx = w < vw ? (vw - w) / 2 : Math.min(rand, Math.max(vw - w - rand, Z.tx));
  Z.ty = h < vh ? (vh - h) / 2 : Math.min(rand, Math.max(vh - h - rand, Z.ty));
}
let rafAusstehend = false, letzteS = 0;
function zeichne() {
  if (rafAusstehend) return;
  rafAusstehend = true;
  requestAnimationFrame(() => {
    rafAusstehend = false;
    begrenze();
    welt.style.transform = `translate(${Z.tx}px, ${Z.ty}px) scale(${Z.s})`;
    welt.style.setProperty('--inv', invFuer(Z.s));  // Symbole in der Übersicht etwas kleiner
    welt.style.setProperty('--linv', 1 / Z.s);
    ebDeko.style.display = Z.s > 5 ? 'none' : '';   // Rahmen/Wappen nur in der Übersicht (stark vergrößert überfordert das SVG den Browser)
    ladeKacheln();
    if (Math.abs(Math.log(Z.s / (letzteS || 1))) > 0.02) { aktualisiereSichtbarkeit(); letzteS = Z.s; }
    merkeHash();
  });
}
function zoomUm(faktor, cx, cy) {
  const s2 = Math.min(sMax, Math.max(sMin(), Z.s * faktor));
  const wx = (cx - Z.tx) / Z.s, wy = (cy - Z.ty) / Z.s;
  Z.s = s2; Z.tx = cx - wx * s2; Z.ty = cy - wy * s2;
  zeichne();
}
function gehZu(x, y, s, sanft = true) {
  const ziel = { s: Math.min(sMax, Math.max(sMin(), s)) };
  ziel.tx = karte.clientWidth / 2 - x * ziel.s; ziel.ty = karte.clientHeight / 2 - y * ziel.s;
  if (!sanft) { Object.assign(Z, ziel); zeichne(); return; }
  const start = { s: Z.s, tx: Z.tx, ty: Z.ty }, t0 = performance.now(), dauer = 450;
  const schritt = now => {
    const t = Math.min(1, (now - t0) / dauer), k = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    const ls = Math.exp(Math.log(start.s) + (Math.log(ziel.s) - Math.log(start.s)) * k);
    // Mittelpunkt in Weltkoordinaten interpolieren, damit der Flug ruhig wirkt
    const c0x = (karte.clientWidth / 2 - start.tx) / start.s, c0y = (karte.clientHeight / 2 - start.ty) / start.s;
    const cx = c0x + (x - c0x) * k, cy = c0y + (y - c0y) * k;
    Z.s = ls; Z.tx = karte.clientWidth / 2 - cx * ls; Z.ty = karte.clientHeight / 2 - cy * ls;
    zeichne();
    if (t < 1) requestAnimationFrame(schritt);
  };
  requestAnimationFrame(schritt);
}
function ganzAzeroth(sanft = true) { gehZu(W / 2, H / 2, fit(), sanft); }

/* Maus, Touch, Tastatur */
const zeiger = new Map();
let pinch = null, gezogen = false;
karte.addEventListener('pointerdown', e => {
  if (e.target.closest('.zoom-knoepfe, #info')) return;
  karte.setPointerCapture(e.pointerId);
  zeiger.set(e.pointerId, { x: e.clientX, y: e.clientY });
  gezogen = false;
  if (zeiger.size === 2) {
    const [a, b] = [...zeiger.values()];
    pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s: Z.s };
  }
  karte.classList.add('ziehen');
});
karte.addEventListener('pointermove', e => {
  if (!zeiger.has(e.pointerId)) return;
  const alt = zeiger.get(e.pointerId), neu = { x: e.clientX, y: e.clientY };
  zeiger.set(e.pointerId, neu);
  const r = karte.getBoundingClientRect();
  if (zeiger.size === 2 && pinch) {
    const [a, b] = [...zeiger.values()];
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    const cx = (a.x + b.x) / 2 - r.left, cy = (a.y + b.y) / 2 - r.top;
    Z.tx += (neu.x - alt.x) / 2; Z.ty += (neu.y - alt.y) / 2;
    zoomUm((pinch.s * d / pinch.d) / Z.s, cx, cy);
  } else {
    if (Math.abs(neu.x - alt.x) + Math.abs(neu.y - alt.y) > 0) gezogen = true;
    Z.tx += neu.x - alt.x; Z.ty += neu.y - alt.y; zeichne();
  }
});
const ende = e => { zeiger.delete(e.pointerId); if (zeiger.size < 2) pinch = null; if (!zeiger.size) karte.classList.remove('ziehen'); };
karte.addEventListener('pointerup', ende); karte.addEventListener('pointercancel', ende);
karte.addEventListener('wheel', e => {
  e.preventDefault();
  const r = karte.getBoundingClientRect();
  zoomUm(Math.pow(1.0018, -e.deltaY * (e.deltaMode === 1 ? 30 : 1)), e.clientX - r.left, e.clientY - r.top);
}, { passive: false });
karte.addEventListener('dblclick', e => { const r = karte.getBoundingClientRect(); zoomUm(2, e.clientX - r.left, e.clientY - r.top); });
karte.addEventListener('click', e => { if (!gezogen && !e.target.closest('#info, .mk, .zl, .hs')) $('#info').hidden = true; });
karte.addEventListener('keydown', e => {
  const m = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key];
  if (m) { Z.tx += m[0]; Z.ty += m[1]; zeichne(); e.preventDefault(); }
  if (e.key === '+' || e.key === '=') zoomUm(1.4, karte.clientWidth / 2, karte.clientHeight / 2);
  if (e.key === '-') zoomUm(1 / 1.4, karte.clientWidth / 2, karte.clientHeight / 2);
});
$('#zoom-rein').onclick = () => zoomUm(1.6, karte.clientWidth / 2, karte.clientHeight / 2);
$('#zoom-raus').onclick = () => zoomUm(1 / 1.6, karte.clientWidth / 2, karte.clientHeight / 2);
$('#zoom-alles').onclick = () => ganzAzeroth();
window.addEventListener('resize', () => {
  if (!karte.clientWidth) return;
  if (!(Z.s > 0) || Z.s < sMin()) ganzAzeroth(false); else zeichne();
});

/* ---------------- Info-Karte ---------------- */
function zeile(k, v) { return v || v === 0 ? `<dt>${k}</dt><dd>${v}</dd>` : ''; }
function zeigeInfo(e) {
  const box = $('#info');
  let h = '<button class="zu" aria-label="Schließen">×</button>';
  const q = t => t ? `<div class="q">Quelle: ${esc(t)}</div>` : '';
  if (e.art === 'zone') {
    h += `<h4>${esc(e.name)}${e.neu ? '<span class="marke">Neu in Forever</span>' : ''}</h4><div class="typ">Zone</div><dl>` +
      (zonenStufen() ? zeile('Quest-Stufen', e.stufe ? stufeTxt(e.stufe) : 'keine Angabe') : '') + zeile('Gebiet', fraktionName[e.fraktion]) + zeile('Angeln ab', e.angeln) + '</dl>' +
      (zonenStufen() && e.stufe_hinweis ? `<div class="hinweis"><b>Zur Stufe:</b> ${esc(e.stufe_hinweis)}</div>` : '') +
      (e.schematisch ? '<div class="hinweis">Liegt auf einer eigenen Karte. Die Lage hier ist schematisch.</div>' : '') +
      `<div class="hinweis"><button class="knopf-zoom">Hineinzoomen</button></div>` + q((zonenStufen() ? O.quellen.zonenstufen + ' · ' : '') + O.quellen.client);
  } else if (e.art === 'instanz') {
    const typ = { dungeon: 'Dungeon', raid: 'Schlachtzug', komplex: 'Instanzkomplex' }[e.typ];
    h += `<h4>${esc(e.name)}${e.neu ? '<span class="marke">Neu in Forever</span>' : ''}${e.status ? `<span class="marke warn">${esc(e.status)}</span>` : ''}</h4><div class="typ">${typ}${e.zone ? ' · ' + esc(e.zone) : ''}</div><dl>` +
      zeile('Stufe', stufeTxt(e.stufe)) + zeile('Spieler', e.spieler) + zeile('Fraktion', e.fraktion ? fraktionName[e.fraktion] : '') + '</dl>';
    if (e.teile) h += '<dl style="margin-top:8px">' + e.teile.map(t => zeile(t.typ === 'raid' ? 'Raid' : 'Dungeon', `${esc(t.name)} (${t.spieler})`) +
      (t.bosse ? zeile(`${t.bosse.length} Bosse`, `<span class="bosse">${t.bosse.map(esc).join(' · ')}</span>`) : '')).join('') + '</dl>';
    if (e.bosse) h += `<dl>${zeile(`${e.bosse.length} Bosse`, `<span class="bosse">${e.bosse.map(esc).join(' · ')}</span>`)}</dl>`;
    if (e.ungefaehr) h += '<div class="hinweis"><b>Lage ungefähr</b></div>';
    if (e.hinweis) h += `<div class="hinweis">${esc(e.hinweis)}</div>`;
    h += q(e.quelle);
  } else if (e.art === 'eigen' || e.art === 'geteilt') {
    const m = e.art === 'eigen' ? MARK.liste.find(x => x.id === e.id) : MARK.geteilt[e.i];
    if (!m) return;
    h += `<h4>${esc(m.name)}</h4><div class="typ">${e.art === 'eigen' ? 'Eigene Markierung' : 'Geteilte Markierung (noch nicht übernommen)'}${m.zeit ? ' · ' + new Date(m.zeit).toLocaleDateString('de-DE') : ''}</div>` +
      (m.notiz ? `<div class="hinweis" style="white-space:pre-wrap">${esc(m.notiz)}</div>` : '') +
      `<div class="hinweis knopfreihe">` + (e.art === 'eigen'
        ? `<button data-m="bearbeiten">Bearbeiten</button><button data-m="verschieben">Verschieben</button>`
        : `<button data-m="uebernehmen">In meine Markierungen übernehmen</button>`) + `</div>`;
  } else if (e.art === 'stadt') {
    h += `<h4>${esc(e.name)}</h4><div class="typ">Hauptstadt · ${fraktionName[e.fraktion]}</div><div class="hinweis"><button class="knopf-zoom">Stadtplan zeigen</button></div>`;
  } else if (e.art === 'flug') {
    h += `<h4>${esc(e.name)}</h4><div class="typ">Flugpunkt · ${fraktionName[e.fraktion]}</div>` + q(O.quellen.leatrix);
  } else if (e.art === 'reise') {
    h += `<h4>${esc(e.name)}</h4><div class="typ">${e.art_text ? esc(e.art_text) : { boot: 'Schiff', zeppelin: 'Zeppelin', bahn: 'Tiefenbahn', portal: 'Portal' }[e.art2 || e.art] || 'Reise'} · ${esc(e.zone)} · ${fraktionName[e.fraktion]}</div>` + q(e.quelle || O.quellen.leatrix);
  } else if (e.art === 'gasthaus') {
    h += `<h4>${esc(e.ort && e.ort !== e.zone ? 'Gasthaus ' + e.ort : 'Gasthaus')}${e.neu ? '<span class="marke">Neu in Forever</span>' : ''}</h4><div class="typ">${esc(e.zone)} · ${fraktionName[e.fraktion]}</div><dl>` +
      zeile('Gastwirt', esc(e.name)) + '</dl>' + (e.unsicher ? `<div class="hinweis"><b>Noch zu prüfen:</b> ${esc(e.unsicher)}</div>` : '') + q(e.quelle);
  } else if (e.art === 'geist') {
    h += `<h4>Geistheiler</h4><div class="typ">${esc(e.zone)}</div>` + q(e.quelle || O.quellen.leatrix);
  }
  box.innerHTML = h; box.hidden = false;
  box.querySelector('.zu').onclick = () => { box.hidden = true; };
  const kz = box.querySelector('.knopf-zoom');
  if (kz) kz.onclick = () => {
    if (e.art === 'zone') { const r = K.zonen.find(z => z.id === e.id).rect; gehZu(r[0] + r[2] / 2, r[1] + r[3] / 2, Math.min(karte.clientWidth / r[2], karte.clientHeight / r[3]) * 0.95); }
    else { const r = e.rect; gehZu(r[0] + r[2] / 2, r[1] + r[3] / 2, Math.min(karte.clientWidth / r[2], karte.clientHeight / r[3]) * 0.95); }
  };
  box.querySelectorAll('[data-m]').forEach(b => b.onclick = () => markAktion(b.dataset.m, e));
}

/* ---------------- Seitenleiste ---------------- */
function anzahl(id) {
  const c = {
    zonen: O.zonen.length, zonenlevel: O.zonen.filter(z => z.stufe).length, hauptstaedte: O.hauptstaedte.length, siedlungen: O.siedlungen.length,
    dungeons: O.instanzen.filter(i => i.typ === 'dungeon').length, raids: O.instanzen.filter(i => i.typ === 'raid').length,
    flugpunkte: O.flugpunkte.filter(f => sichtbarFuerFraktion(f.fraktion)).length,
    flugrouten: O.flugrouten.filter(f => sichtbarFuerFraktion(f.fraktion)).length,
    schiffe: O.reisen.filter(r => r.art !== 'portal' && sichtbarFuerFraktion(r.fraktion)).length,
    portale: O.reisen.filter(r => r.art === 'portal' && sichtbarFuerFraktion(r.fraktion)).length, geistheiler: O.geistheiler.length,
    gasthaeuser: (O.gasthaeuser || []).filter(g => sichtbarFuerFraktion(g.fraktion)).length,
    eigene: MARK.liste.length + MARK.geteilt.length,
  };
  return c[id];
}
function baueEbenen() {
  $('#ebenen').innerHTML = EBENEN.map(e => `<label class="ebene" title="${esc(e.hinweis || '')}"><input type="checkbox" data-ebene="${e.id}" ${Z.ebenen.has(e.id) ? 'checked' : ''}>
    <span class="sym">${e.sym}</span><span>${e.name}</span><span class="anz">${anzahl(e.id)}</span></label>`).join('');
  $('#ebenen').querySelectorAll('input').forEach(i => i.onchange = () => {
    i.checked ? Z.ebenen.add(i.dataset.ebene) : Z.ebenen.delete(i.dataset.ebene);
    Z.preset = null; markiereAktiv('#stufen-wahl', 'preset', null);
    if (i.dataset.ebene === 'zonenlevel') baueMarker();   // Beschriftung neu aufbauen (Platzbedarf ändert sich)
    baueLinien(); aktualisiereSichtbarkeit(); merkeHash();
  });
}
function markiereAktiv(sel, attr, wert) { document.querySelectorAll(`${sel} button`).forEach(b => b.classList.toggle('aktiv', b.dataset[attr] === wert)); }
function setzeDesign(d) {
  Z.design = d;
  document.body.className = document.body.className.replace(/design-\w+/, 'design-' + d);
  markiereAktiv('#design-wahl', 'design', d);
  baueBilder(); merkeHash();
}
function setzeFraktion(f) {
  Z.fraktion = f;
  document.body.className = document.body.className.replace(/fraktion-\w+/, 'fraktion-' + f);
  markiereAktiv('.fraktion-schalter', 'fraktion', f);
  baueEbenen(); baueLinien(); aktualisiereSichtbarkeit(); merkeHash();
}
function setzePreset(p) {
  Z.preset = p; Z.ebenen = new Set(PRESETS[p]);
  markiereAktiv('#stufen-wahl', 'preset', p);
  baueMarker(); baueEbenen(); baueLinien(); aktualisiereSichtbarkeit(); merkeHash();
}
document.querySelectorAll('#design-wahl button').forEach(b => {
  b.onclick = () => setzeDesign(b.dataset.design);
  if (!DESIGNS_AKTIV.includes(b.dataset.design)) b.hidden = true;
});
$('#design-bereich').hidden = DESIGNS_AKTIV.length < 2;  // eine einzige Wahl braucht keinen Schalter
// Holzkarte (Foto): privates Bild, liegt nur lokal (nicht auf GitHub) – Knopf nur zeigen, wenn aktiv und die Datei da ist
if (DESIGNS_AKTIV.includes('holzfoto')) { const probe = new Image(); probe.onload = () => { $('[data-design=holzfoto]').hidden = false; }; probe.src = 'karten/design_holzfoto.webp'; }
document.querySelectorAll('.fraktion-schalter button').forEach(b => b.onclick = () => setzeFraktion(b.dataset.fraktion));
document.querySelectorAll('#stufen-wahl button').forEach(b => b.onclick = () => setzePreset(b.dataset.preset));
$('#menue-knopf').onclick = () => document.body.classList.toggle('menue-offen');

/* ---------------- Suche ---------------- */
const TYPEN = [['alle', 'Alle'], ['eigen', 'Eigene'], ['zone', 'Zonen'], ['ort', 'Städte & Orte'], ['dungeon', 'Dungeons'], ['raid', 'Raids'], ['flug', 'Flugpunkte'], ['reise', 'Reisen']];
let suchTyp = 'alle';
const INDEX = [];
function baueIndex() {
  O.zonen.forEach(z => INDEX.push({ typ: 'zone', name: z.name, get info() { return zonenStufen() && z.stufe ? 'Quest-Stufen ' + stufeTxt(z.stufe) : 'Zone'; }, pos: z.label, s: 5, eintrag: { art: 'zone', ...z }, ebene: 'zonen' }));
  O.hauptstaedte.forEach(h => INDEX.push({ typ: 'ort', name: h.name, info: 'Hauptstadt', pos: h.pos, s: 12, eintrag: { art: 'stadt', ...h }, ebene: 'hauptstaedte' }));
  O.siedlungen.forEach(o => INDEX.push({ typ: 'ort', name: o.name, info: 'Ort', pos: o.pos, s: 9, ebene: 'siedlungen' }));
  O.instanzen.forEach(i => {
    if (!i.pos) return;
    const typ = i.typ === 'komplex' ? 'raid' : i.typ;
    INDEX.push({ typ, name: i.name, info: (i.typ === 'raid' ? 'Raid' : i.typ === 'komplex' ? 'Instanzen' : 'Dungeon') + (i.stufe ? ' · ' + stufeTxt(i.stufe) : ''), pos: i.pos, s: 8, eintrag: { art: 'instanz', ...i }, ebene: i.typ === 'dungeon' ? 'dungeons' : 'raids' });
    (i.teile || []).forEach(t => INDEX.push({ typ: t.typ, name: t.name, info: i.name.replace(/^(Der|Das) /, 'im ').replace(/^Die /, 'in der ').replace(/^(?!im |in der )/, 'im '), pos: i.pos, s: 8, eintrag: { art: 'instanz', ...i }, ebene: t.typ === 'dungeon' ? 'dungeons' : 'raids' }));
  });
  O.flugpunkte.forEach(f => INDEX.push({ typ: 'flug', name: f.name, info: 'Flugpunkt · ' + fraktionName[f.fraktion], pos: f.pos, s: 8, eintrag: { art: 'flug', ...f }, ebene: 'flugpunkte', fraktion: f.fraktion }));
  (O.gasthaeuser || []).forEach(g => INDEX.push({ typ: 'ort', name: g.name, info: 'Gastwirt · ' + gasthausName(g), pos: g.pos, s: 10, eintrag: { art: 'gasthaus', ...g }, ebene: 'gasthaeuser', fraktion: g.fraktion }));
  O.reisen.forEach(r => INDEX.push({ typ: 'reise', name: r.name, info: r.zone, pos: r.pos, s: 9, eintrag: { ...r, art2: r.art, art: 'reise' }, ebene: r.art === 'portal' ? 'portale' : 'schiffe', fraktion: r.fraktion }));
  // Angezeigt wird der Client-Name; „Stormwind“ und alte deutsche Namen (Eisenschmiede, Unterstadt …) bleiben suchbar
  const alias = {};
  const sammle = o => { if (Array.isArray(o)) o.forEach(sammle); else if (o && typeof o === 'object') { const a = [o.name_client, o.name_alt].filter(Boolean).join(' '); if (a) alias[o.name] = a; Object.values(o).forEach(sammle); } };
  sammle(O);
  INDEX.forEach(x => x.n = norm(x.name + (alias[x.name] ? ' ' + alias[x.name] : '')));
}
function suche() {
  const q = norm($('#suche').value.trim());
  const ul = $('#treffer');
  if (!q) { ul.innerHTML = ''; return; }
  const pool = INDEX.concat(MARK.liste.map(m => ({ typ: 'eigen', name: m.name, info: 'Eigene Markierung', pos: m.pos, s: Math.max(Z.s, 4),
    eintrag: { art: 'eigen', id: m.id }, ebene: 'eigene', n: norm(m.name + ' ' + (m.notiz || '')) })));
  const treffer = pool.filter(x => (suchTyp === 'alle' || x.typ === suchTyp) && x.n.includes(q))
    .sort((a, b) => (a.n.startsWith(q) ? 0 : 1) - (b.n.startsWith(q) ? 0 : 1) || a.name.localeCompare(b.name, 'de')).slice(0, 40);
  ul.innerHTML = treffer.length ? treffer.map(t => `<li data-i="${pool.indexOf(t)}">${esc(t.name)} <small>${esc(t.info)}</small></li>`).join('') : '<li><small>Nichts gefunden</small></li>';
  ul.querySelectorAll('li[data-i]').forEach(li => li.onclick = () => springe(pool[+li.dataset.i]));
}
function springe(t) {
  if (t.ebene && !Z.ebenen.has(t.ebene)) { Z.ebenen.add(t.ebene); baueEbenen(); baueLinien(); }
  if (t.fraktion && !sichtbarFuerFraktion(t.fraktion)) meldung(`Hinweis: ${t.name} gehört zur ${fraktionName[t.fraktion]} – oben umschalten, um ihn auf der Karte zu sehen.`);
  gehZu(t.pos[0], t.pos[1], Math.max(Z.s, t.s));
  if (t.eintrag) setTimeout(() => zeigeInfo(t.eintrag), 460);
  document.body.classList.remove('menue-offen');
  setTimeout(aktualisiereSichtbarkeit, 480);
}
$('#suche-filter').innerHTML = TYPEN.map(([k, n]) => `<button data-typ="${k}" class="${k === 'alle' ? 'aktiv' : ''}">${n}</button>`).join('');
document.querySelectorAll('#suche-filter button').forEach(b => b.onclick = () => { suchTyp = b.dataset.typ; markiereAktiv('#suche-filter', 'typ', suchTyp); suche(); });
$('#suche').addEventListener('input', suche);
$('#suche').addEventListener('keydown', e => { if (e.key === 'Enter') { const li = $('#treffer li[data-i]'); if (li) li.click(); } });

/* ---------------- Teilen-Link (Ansicht im Adress-Anker) ---------------- */
let hashTimer = null;
function merkeHash() {
  clearTimeout(hashTimer);
  hashTimer = setTimeout(() => {
    const cx = (karte.clientWidth / 2 - Z.tx) / Z.s, cy = (karte.clientHeight / 2 - Z.ty) / Z.s;
    const p = new URLSearchParams();
    p.set('v', `${cx.toFixed(1)},${cy.toFixed(1)},${(Z.s / fit()).toFixed(2)}`);
    if (Z.design !== DESIGNS_AKTIV[0]) p.set('d', Z.design);
    if (Z.fraktion !== 'allianz') p.set('f', Z.fraktion);
    if (Z.preset) { if (Z.preset !== 'normal') p.set('p', Z.preset); } else p.set('e', [...Z.ebenen].join(','));
    history.replaceState(null, '', '#' + p.toString());
  }, 250);
}
function leseHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  if (p.get('d') && DESIGNS_AKTIV.includes(p.get('d'))) Z.design = p.get('d');  // alte Links auf ausgeblendete Designs landen beim Standard
  if (p.get('f') === 'horde') Z.fraktion = 'horde';
  if (p.get('p') && PRESETS[p.get('p')]) { Z.preset = p.get('p'); Z.ebenen = new Set(PRESETS[Z.preset]); }
  if (p.get('e')) { Z.preset = null; Z.ebenen = new Set(p.get('e').split(',').filter(x => EBENEN.some(e => e.id === x))); }
  if (p.get('m')) MARK.geteilt = markDekodieren(p.get('m'));
  const v = (p.get('v') || '').split(',').map(Number);
  return v.length === 3 && v.every(isFinite) ? v : null;
}
function meldung(t) { const m = $('#meldung'); m.textContent = t; m.hidden = false; clearTimeout(m._t); m._t = setTimeout(() => m.hidden = true, 3500); }
$('#teilen').onclick = async () => {
  merkeHash();
  setTimeout(async () => {
    const mit = Z.ebenen.has('eigene') && MARK.liste.length;
    const url = location.href + (mit ? '&m=' + markKodieren(MARK.liste) : '');
    try { await navigator.clipboard.writeText(url); meldung(mit ? `Link kopiert – mit ${MARK.liste.length} eigenen Markierung${MARK.liste.length > 1 ? 'en' : ''}.` : 'Link kopiert – er öffnet genau diese Ansicht.'); }
    catch { prompt('Link zum Kopieren:', url); }
  }, 300);
};

/* ---------------- Eigene Markierungen ----------------
   Gespeichert im localStorage dieses Browsers (Schlüssel MSPEICHER). Export/Import als JSON-Datei, Teilen über den Link (#…&m=…). */
const MSPEICHER = 'wowmap.markierungen.v1';
const MFARBE = { rot: '#e0413a', gold: '#f0c24a', gruen: '#3fbf5a', blau: '#4f8ff7', lila: '#b07cff', weiss: '#f4f1ea' };
const MFARBNAME = { rot: 'Rot', gold: 'Gold', gruen: 'Grün', blau: 'Blau', lila: 'Lila', weiss: 'Weiß' };
const pinRahmen = (c, innen) => `<svg viewBox="0 0 24 24"><path d="M12 1.5a7.5 7.5 0 0 1 7.5 7.5c0 5.4-7.5 13.5-7.5 13.5S4.5 14.4 4.5 9A7.5 7.5 0 0 1 12 1.5z" fill="${c}" stroke="#1b1610" stroke-width="1.4"/>${innen}</svg>`;
const MSYM = {
  pin: c => pinRahmen(c, '<circle cx="12" cy="9" r="2.8" fill="#1b1610"/>'),
  stern: c => pinRahmen(c, '<path d="M12 4.6l1.35 2.75 3.03.44-2.19 2.13.52 3.02L12 11.5l-2.71 1.44.52-3.02-2.19-2.13 3.03-.44z" fill="#1b1610"/>'),
  fahne: c => pinRahmen(c, '<path d="M9.3 14V4.8M9.3 5h6l-1.6 2.2 1.6 2.2h-6" fill="#1b1610" stroke="#1b1610" stroke-width="1.3" stroke-linejoin="round"/>'),
  treff: c => pinRahmen(c, '<path d="M8.6 5.6l6.8 6.8M15.4 5.6l-6.8 6.8" stroke="#1b1610" stroke-width="2.2" stroke-linecap="round"/>'),
  warn: c => pinRahmen(c, '<path d="M12 4.6v5.2" stroke="#1b1610" stroke-width="2.4" stroke-linecap="round"/><circle cx="12" cy="12.6" r="1.4" fill="#1b1610"/>'),
  truhe: c => pinRahmen(c, `<rect x="7.6" y="6.4" width="8.8" height="6.4" rx="1" fill="#1b1610"/><path d="M7.6 8.8h8.8" stroke="${c}" stroke-width="1"/><rect x="11.2" y="8.2" width="1.6" height="2" fill="${c}"/>`),
};
const MSYMNAME = { pin: 'Stecknadel', stern: 'Stern', fahne: 'Fahne', treff: 'Treffpunkt', warn: 'Achtung', truhe: 'Schatz' };
function gueltig(m) {
  return !!m && typeof m.name === 'string' && Array.isArray(m.pos) && m.pos.length === 2 && m.pos.every(Number.isFinite)
    && m.pos[0] > -200 && m.pos[0] < W + 200 && m.pos[1] > -200 && m.pos[1] < H + 200;
}
function aufbereiten(m) {
  return { id: m.id || 'm' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), name: String(m.name).slice(0, 60) || 'Markierung',
    notiz: String(m.notiz || '').slice(0, 500), sym: MSYM[m.sym] ? m.sym : 'pin', farbe: MFARBE[m.farbe] ? m.farbe : 'rot',
    pos: [Math.round(m.pos[0] * 100) / 100, Math.round(m.pos[1] * 100) / 100], zeit: m.zeit || Date.now() };
}
try { MARK.liste = (JSON.parse(localStorage.getItem(MSPEICHER) || '[]') || []).filter(gueltig).map(aufbereiten); } catch { MARK.liste = []; }
function markSpeichern() {
  try { localStorage.setItem(MSPEICHER, JSON.stringify(MARK.liste)); }
  catch { meldung('Speichern nicht möglich – der Browser blockiert den lokalen Speicher (privates Fenster?). Bitte exportieren.'); }
  markNeuZeichnen();
}
function markNeuZeichnen() { baueMarker(); aktualisiereSichtbarkeit(); baueEbenen(); markListe(); }
function markListe() {
  const ul = $('#mark-liste');
  ul.innerHTML = MARK.liste.length ? MARK.liste.map(m => `<li data-id="${m.id}">${MSYM[m.sym](MFARBE[m.farbe])}<span>${esc(m.name)}</span></li>`).join('')
    : '<li><span class="leer">Noch keine Markierungen.</span></li>';
  ul.querySelectorAll('li[data-id]').forEach(li => li.onclick = () => {
    const m = MARK.liste.find(x => x.id === li.dataset.id);
    if (!Z.ebenen.has('eigene')) { Z.ebenen.add('eigene'); baueEbenen(); aktualisiereSichtbarkeit(); }
    gehZu(m.pos[0], m.pos[1], Math.max(Z.s, 4)); setTimeout(() => zeigeInfo({ art: 'eigen', id: m.id }), 460);
    document.body.classList.remove('menue-offen');
  });
  const g = $('#mark-geteilt');
  g.hidden = !MARK.geteilt.length;
  if (MARK.geteilt.length) {
    g.innerHTML = `Der Link enthält ${MARK.geteilt.length} geteilte Markierung${MARK.geteilt.length > 1 ? 'en' : ''} (gestrichelt). Sie werden erst gespeichert, wenn du sie übernimmst.<button id="mark-alle-uebernehmen">Alle übernehmen</button>`;
    $('#mark-alle-uebernehmen').onclick = () => { const n = uebernehmen(MARK.geteilt); MARK.geteilt = []; markSpeichern(); meldung(`${n} Markierung${n === 1 ? '' : 'en'} übernommen.`); };
  }
}
function uebernehmen(neue) {
  let n = 0;
  for (const m of neue) {
    if (!gueltig(m)) continue;
    const doppelt = MARK.liste.some(x => (m.id && x.id === m.id) || (x.name === m.name && Math.hypot(x.pos[0] - m.pos[0], x.pos[1] - m.pos[1]) < 0.05));
    if (!doppelt) { MARK.liste.push(aufbereiten(m)); n++; }
  }
  return n;
}
// Teilen-Link: kompakt als [x, y, name, sym, farbe, notiz], UTF-8 → Base64url
function markKodieren(liste) {
  const daten = JSON.stringify(liste.map(m => [m.pos[0], m.pos[1], m.name, m.sym, m.farbe, m.notiz || '']));
  let bin = ''; new TextEncoder().encode(daten).forEach(b => { bin += String.fromCharCode(b); });
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function markDekodieren(t) {
  try {
    const bin = atob(t.replace(/-/g, '+').replace(/_/g, '/'));
    const arr = JSON.parse(new TextDecoder().decode(Uint8Array.from(bin, c => c.charCodeAt(0))));
    return arr.map(a => ({ pos: [a[0], a[1]], name: a[2], sym: a[3], farbe: a[4], notiz: a[5] })).filter(gueltig).map(m => ({ ...aufbereiten(m), id: null })).slice(0, 200);
  } catch { return []; }
}
// Setzen: Knopf + Klick/Tipp auf die Karte, oder rechte Maustaste
let setzModus = null;  // null | { id } (id gesetzt = verschieben)
function starteSetzen(id = null) {
  setzModus = { id }; document.body.classList.add('setzen'); document.body.classList.remove('menue-offen');
  meldung(id ? 'Neue Stelle auf der Karte anklicken (Esc bricht ab).' : 'Auf die Karte klicken oder tippen, wo die Markierung hin soll (Esc bricht ab).');
}
function beendeSetzen() { setzModus = null; document.body.classList.remove('setzen'); }
const weltPunkt = (cx, cy) => { const r = karte.getBoundingClientRect(); return [(cx - r.left - Z.tx) / Z.s, (cy - r.top - Z.ty) / Z.s]; };
$('#mark-setzen').onclick = () => { if (setzModus) beendeSetzen(); else starteSetzen(); };
karte.addEventListener('click', e => {
  if (!setzModus || gezogen || e.target.closest('.zoom-knoepfe, #info')) return;
  e.stopPropagation(); e.preventDefault();
  const pos = weltPunkt(e.clientX, e.clientY), id = setzModus.id;
  beendeSetzen();
  if (id) { const m = MARK.liste.find(x => x.id === id); if (m) { m.pos = aufbereiten({ ...m, pos }).pos; markSpeichern(); zeigeInfo({ art: 'eigen', id }); } }
  else oeffneMarkDialog(null, pos);
}, true);
karte.addEventListener('contextmenu', e => {
  if (e.target.closest('#info, .zoom-knoepfe')) return;
  e.preventDefault(); beendeSetzen(); oeffneMarkDialog(null, weltPunkt(e.clientX, e.clientY));
});
document.addEventListener('keydown', e => { if (e.key === 'Escape' && setzModus) { beendeSetzen(); meldung('Setzen abgebrochen.'); } });
// Dialog
const mdlg = $('#mark-dialog'), mform = mdlg.querySelector('form');
$('#mark-symbole').innerHTML = Object.keys(MSYM).map(k => `<label title="${MSYMNAME[k]}"><input type="radio" name="sym" value="${k}"><span>${MSYM[k]('#f0c24a')}</span></label>`).join('');
$('#mark-farben').innerHTML = Object.keys(MFARBE).map(k => `<label title="${MFARBNAME[k]}"><input type="radio" name="farbe" value="${k}"><span><i class="farbe" style="background:${MFARBE[k]}"></i></span></label>`).join('');
let mBearbeitet = null;
function oeffneMarkDialog(id, pos) {
  const m = id ? MARK.liste.find(x => x.id === id) : null;
  mBearbeitet = { id, pos: m ? m.pos : pos };
  $('#meldung').hidden = true;
  $('#mark-titel').textContent = m ? 'Markierung bearbeiten' : 'Neue Markierung';
  mform.elements.name.value = m ? m.name : ''; mform.elements.notiz.value = m ? m.notiz : '';
  let symVor = 'pin', farbVor = 'rot';
  try { symVor = localStorage.getItem(MSPEICHER + '.sym') || symVor; farbVor = localStorage.getItem(MSPEICHER + '.farbe') || farbVor; } catch { }
  mform.elements.sym.value = m ? m.sym : symVor;
  mform.elements.farbe.value = m ? m.farbe : farbVor;
  $('#mark-loeschen').hidden = !m;
  mdlg.returnValue = ''; mdlg.showModal(); mform.elements.name.focus();
}
mdlg.addEventListener('close', () => {
  const r = mdlg.returnValue, b = mBearbeitet; mBearbeitet = null;
  if (!b) return;
  if (r === 'loeschen') {
    const m = MARK.liste.find(x => x.id === b.id);
    if (m && confirm(`„${m.name}“ wirklich löschen? Das lässt sich nicht rückgängig machen.`)) {
      MARK.liste = MARK.liste.filter(x => x.id !== b.id); markSpeichern(); $('#info').hidden = true; meldung('Markierung gelöscht.');
    }
    return;
  }
  if (r !== 'speichern') return;
  const el = mform.elements;
  const werte = { name: el.name.value.trim(), notiz: el.notiz.value.trim(), sym: el.sym.value, farbe: el.farbe.value };
  try { localStorage.setItem(MSPEICHER + '.sym', werte.sym); localStorage.setItem(MSPEICHER + '.farbe', werte.farbe); } catch { }
  let id = b.id;
  if (id) { const i = MARK.liste.findIndex(x => x.id === id); MARK.liste[i] = aufbereiten({ ...MARK.liste[i], ...werte }); }
  else { const m = aufbereiten({ ...werte, pos: b.pos }); MARK.liste.push(m); id = m.id; }
  Z.ebenen.add('eigene');
  markSpeichern(); zeigeInfo({ art: 'eigen', id });
});
function markAktion(was, e) {
  if (was === 'bearbeiten') oeffneMarkDialog(e.id);
  if (was === 'verschieben') { $('#info').hidden = true; starteSetzen(e.id); }
  if (was === 'uebernehmen') { uebernehmen(MARK.geteilt.splice(e.i, 1)); markSpeichern(); $('#info').hidden = true; meldung('Markierung übernommen.'); }
}
// Export / Import
$('#mark-export').onclick = () => {
  if (!MARK.liste.length) { meldung('Noch keine Markierungen zum Exportieren.'); return; }
  const datei = new Blob([JSON.stringify({ format: 'wow-map-markierungen', version: 1, exportiert: new Date().toISOString(), markierungen: MARK.liste }, null, 1)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(datei); a.download = `azeroth-markierungen-${new Date().toISOString().slice(0, 10)}.json`;
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
};
$('#mark-import').onclick = () => $('#mark-datei').click();
$('#mark-datei').onchange = async ev => {
  const f = ev.target.files[0]; ev.target.value = '';
  if (!f) return;
  try {
    const d = JSON.parse(await f.text());
    const liste = Array.isArray(d) ? d : d.markierungen;
    if (!Array.isArray(liste)) throw new Error('kein Array');
    const n = uebernehmen(liste); markSpeichern();
    meldung(n ? `${n} Markierung${n === 1 ? '' : 'en'} importiert.` : 'Nichts Neues – alle Markierungen waren schon vorhanden.');
  } catch { meldung('Die Datei ist keine gültige Markierungsdatei.'); }
};

/* ---------------- Drucken ----------------
   Baut eigene Druckseiten aus der laufenden Karte (Design, Fraktion, Ebenen) und nutzt den Druckdialog
   des Browsers (@page in Millimetern; „Als PDF speichern“ für Poster). Symbole wachsen mit dem Format (Faktor m). */
const FORMATE = { A4: [297, 210], A3: [420, 297], A2: [594, 420], A1: [841, 594], A0: [1189, 841] };
const PX_MM = 96 / 25.4, HALB = W / 2;
const sichtRechteck = () => [-Z.tx / Z.s, -Z.ty / Z.s, karte.clientWidth / Z.s, karte.clientHeight / Z.s];
function druckSeiten({ inhalt, format, ausrichtung }) {
  const [lang, kurz] = FORMATE[format];
  const hoch = inhalt === 'kleben' || (inhalt === 'ansicht' && ausrichtung === 'hoch');
  const pw = hoch ? kurz : lang, ph = hoch ? lang : kurz, m = Math.sqrt(lang / 297), fussMm = (hoch ? 17 : 12) * m;
  const kw = Math.floor(pw * PX_MM), kh = Math.floor((ph - fussMm) * PX_MM);
  let seiten;
  if (inhalt === 'kleben') {
    const s = Math.min(kw / HALB, kh / H), ty = (kh - H * s) / 2;
    seiten = [{ s, tx: kw - HALB * s, ty, titel: 'Kalimdor', teil: 'Seite 1 von 2 · rechts an Seite 2 anlegen' },
              { s, tx: -HALB * s, ty, titel: 'Östliche Königreiche', teil: 'Seite 2 von 2 · links an Seite 1 anlegen' }];
  } else {
    const r = inhalt === 'azeroth' ? [0, 0, W, H] : sichtRechteck(), s = Math.min(kw / r[2], kh / r[3]);
    seiten = [{ s, tx: kw / 2 - (r[0] + r[2] / 2) * s, ty: kh / 2 - (r[1] + r[3] / 2) * s, titel: inhalt === 'azeroth' ? 'Azeroth' : 'Kartenausschnitt' }];
  }
  return { pw, ph, m, fussMm, kw, kh, seiten };
}
function baueDruck(opt) {
  const d = druckSeiten(opt), ziel = $('#druck');
  ziel.innerHTML = '';
  let st = $('#druck-format');
  if (!st) { st = document.createElement('style'); st.id = 'druck-format'; document.head.append(st); }
  st.textContent = `@page { size: ${d.pw}mm ${d.ph}mm; margin: 0; }`;
  const legende = EBENEN.filter(e => Z.ebenen.has(e.id)).map(e => `<span>${e.sym}${e.name}</span>`).join('');   // Stufen einheitlich in Namensfarbe → keine Farblegende mehr nötig
  const heute = new Date().toLocaleDateString('de-DE');
  if (Z.design !== 'ingame') for (const sd of d.seiten) ladeKacheln([-sd.tx / sd.s, -sd.ty / sd.s, d.kw / sd.s, d.kh / sd.s], sd.s * 3);  // volle Auflösung für den Druck
  const altS = Z.s;
  for (const sd of d.seiten) {
    const sEq = sd.s / d.m;                       // entspricht diesem Bildschirm-Zoom → gleiche Inhaltsdichte
    const invDruck = invFuer(sEq) * sEq * d.m / sd.s;   // Symbolfaktor wie am Bildschirm bei sEq, mal Formatfaktor m
    Z.s = sEq; aktualisiereSichtbarkeit(true, invDruck);   // entzerrt mit den Druckgrößen
    const loecher = namenRechtecke(invDruck);   // Namen sind im Druck um d.m größer → eigene Maske je Seite
    const w = welt.cloneNode(true);
    w.removeAttribute('id'); w.querySelectorAll('[id]').forEach(e => e.removeAttribute('id'));
    { const mid = `${MASKE_ID}-druck-${d.seiten.indexOf(sd)}`, lin = w.querySelector('.ebene-linien');
      lin.querySelector('mask')?.setAttribute('id', mid); lin.querySelector('g[mask]')?.setAttribute('mask', `url(#${mid})`);
      fuelleMaske(lin, loecher); }
    { const gid = `gilde-gold-druck-${d.seiten.indexOf(sd)}`, gr = w.querySelector('.ebene-deko linearGradient');   // Gold-Verlauf des Gildennamens je Seite
      if (gr) { gr.setAttribute('id', gid); w.querySelectorAll('.ebene-deko [fill^="url(#gilde-gold)"]').forEach(t => t.setAttribute('fill', `url(#${gid}) #e9c46a`)); } }
    w.querySelectorAll('.ebene-bild img').forEach(i => { i.style.display = ''; });   // im Druck alle Stufen (feinste liegt oben)
    w.style.transform = `translate(${sd.tx}px, ${sd.ty}px) scale(${sd.s})`;
    w.style.setProperty('--inv', invDruck);
    w.style.setProperty('--linv', d.m / sd.s);
    const seite = document.createElement('div');
    seite.className = 'seite';
    Object.assign(seite.style, { width: d.pw + 'mm', height: d.ph + 'mm' });
    seite.style.setProperty('--m', d.m);
    seite.innerHTML = `<div class="seite-karte" style="width:${d.kw}px;height:${d.kh}px"></div>
      <div class="seite-fuss" style="height:${d.fussMm}mm">
        <img class="logo" src="bilder/wow-forever.png" alt="">
        <div><div class="gilde">Overgeared Underskilled</div><div class="titel">${esc(sd.titel)} · WoW Forever${sd.teil ? ' · ' + sd.teil : ''}</div></div>
        <div class="legende">${legende}</div>
        <div class="rechts">Ansicht ${fraktionName[Z.fraktion]} · Datenstand ${esc(O.stand)} · gedruckt ${heute}<br>Kartengrafik © Blizzard Entertainment · Daten: Forever-Client, Leatrix Maps${Z.ebenen.has('gasthaeuser') ? ', NaowhForever, Wowhead Forever' : ''}</div>
      </div>`;
    seite.firstElementChild.append(w);
    ziel.append(seite);
  }
  Z.s = altS; aktualisiereSichtbarkeit();
  return Promise.all([document.fonts.ready, ...[...ziel.querySelectorAll('img')].map(i => i.decode().catch(() => {}))]);
}
function leereDruck() { $('#druck').innerHTML = ''; }
const dlg = $('#druck-dialog'), dform = dlg.querySelector('form');
function druckInfo() {
  const o = Object.fromEntries(new FormData(dform));
  $('#druck-ausrichtung').style.visibility = o.inhalt === 'ansicht' ? '' : 'hidden';
  const d = druckSeiten(o), [l, k] = FORMATE[o.format];
  const masse = o.inhalt === 'kleben' ? `2 Seiten ${o.format} hoch (${k} × ${l} mm), zusammen ${l} × ${2 * k} mm`
    : `1 Seite ${o.format} ${d.pw > d.ph ? 'quer' : 'hoch'} (${d.pw} × ${d.ph} mm)`;
  const warn = Z.design !== 'ingame' && ['A1', 'A0'].includes(o.format) ? ' Hinweis: Große Formate laden die volle Auflösung nach, das dauert einen Moment.' : '';
  $('#druck-info').textContent = masse + '.' + warn;
}
$('#drucken').onclick = () => {
  dform.ausrichtung.value = karte.clientWidth >= karte.clientHeight ? 'quer' : 'hoch';
  druckInfo(); dlg.showModal();
};
dform.addEventListener('change', druckInfo);
dlg.addEventListener('close', async () => {
  if (dlg.returnValue !== 'drucken') return;
  await baueDruck(Object.fromEntries(new FormData(dform)));
  window.print();
});
// Strg+P ohne Dialog: aktueller Ausschnitt auf A4
window.addEventListener('beforeprint', () => {
  if (!$('#druck').children.length) baueDruck({ inhalt: 'ansicht', format: 'A4', ausrichtung: karte.clientWidth >= karte.clientHeight ? 'quer' : 'hoch' });
});
window.addEventListener('afterprint', () => setTimeout(leereDruck, 0));
window.wowDruck = { baueDruck, leereDruck };  // zum Prüfen der Druckseiten ohne Druckdialog

/* ---------------- Start ---------------- */
$('#quellen-text').innerHTML = `Kartengrafik und Ortsnamen: ${esc(O.quellen.client)}.<br>Zonenstufen (Questlevel): ${esc(O.quellen.zonenstufen)}.<br>Instanzen, Flugpunkte, Reisen: ${esc(O.quellen.leatrix)}.<br>${O.quellen.fahrwege ? esc(O.quellen.fahrwege) + '.<br>' : ''}Neue Raids, Gasthäuser und Geistheiler der neuen Zonen: Wowhead Forever und Add-on NaowhForever. Stand ${esc(O.stand)}.<br>Alle Spielgrafiken © Blizzard Entertainment – nur für die Gilde.`;
const v = leseHash();
document.body.className = `design-${Z.design} fraktion-${Z.fraktion}`;
markiereAktiv('#design-wahl', 'design', Z.design);
markiereAktiv('.fraktion-schalter', 'fraktion', Z.fraktion);
markiereAktiv('#stufen-wahl', 'preset', Z.preset);
baueBilder(); baueMarker(); baueLinien(); baueEbenen(); baueIndex(); markListe();
(function starteAnsicht() {
  if (!karte.clientWidth || !karte.clientHeight) { requestAnimationFrame(starteAnsicht); return; }  // Layout noch nicht fertig
  if (v) gehZu(v[0], v[1], v[2] * fit(), false); else ganzAzeroth(false);
  aktualisiereSichtbarkeit();
})();
document.fonts.ready.then(() => fuelleMaske(ebLinien, namenRechtecke(invFuer(Z.s))));  // Namen ändern mit der Schrift ihre Breite
})();
