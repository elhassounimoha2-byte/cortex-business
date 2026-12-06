(function () {
"use strict";
var $ = function (s, r) { return (r || document).querySelector(s); };
var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
var main = $("#main");
var S = {}, LG = {}, F = [], R = [];
var ST = { q: "", cat: "", niveau: "", fmt: "", sort: "recent" };
var HUES = { or: 174, bordeaux: 335, emeraude: 162, saphir: 212, violet: 258 };
var AR = '<svg viewBox="0 0 24 12" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M0 6h22M17 1l5 5-5 5"/></svg>';
var io = null, toastT = 0;
var MARK = '<svg class="mk" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="M16 15 6 9M16 15 25 5M16 15l11 7M16 15 9 27M6 9 9 27M25 5l2 17"/><g fill="currentColor" stroke="none"><circle cx="16" cy="15" r="4.2"/><circle cx="6" cy="9" r="2.3"/><circle cx="25" cy="5" r="2.3"/><circle cx="27" cy="22" r="2.3"/><circle cx="9" cy="27" r="2.3"/></g></svg>';

/* ---------- utilitaires ---------- */
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
function norm(s) { return String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
function slugify(t) { return norm(t).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
function eur(n) { n = Number(n) || 0; return n.toLocaleString("fr-FR", { style: "currency", currency: "EUR", minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }); }
function safeUrl(u) { return /^https:\/\/[^\s"'<>]+$/i.test(String(u || "").trim()) ? String(u).trim() : ""; }
function dt(d) { return d.toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" }); }
function toast(t) { var e = $("#toast"); e.textContent = t; e.classList.add("on"); clearTimeout(toastT); toastT = setTimeout(function () { e.classList.remove("on"); }, 4200); }
function arr(x) { return Array.isArray(x) ? x : []; }
function em(s) { return esc(s).replace(/\*(.+?)\*/g, "<em>$1</em>"); }

/* mini-markdown sûr (titres, listes, gras, italique, liens https/mailto) */
function inl(s) {
  s = esc(s);
  s = s.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/(^|[^*])\*(?!\s)([^*]+?)\*/g, "$1<em>$2</em>");
  s = s.replace(/\[([^\]]+)\]\((https:\/\/[^\s)]+|mailto:[^\s)]+|#[^\s)]*)\)/g, function (m, t, u) { return '<a href="' + u + '"' + (u.charAt(0) === "h" ? ' target="_blank" rel="noopener noreferrer"' : "") + ">" + t + "</a>"; });
  return s.replace(/\[À COMPLÉTER[^\]]*\]/g, function (m) { return '<mark class="todo">' + m + "</mark>"; });
}
function md(t) {
  var L = String(t || "").replace(/\r/g, "").split("\n"), out = [], p = [], list = null;
  function fp() { if (p.length) { out.push("<p>" + inl(p.join(" ")) + "</p>"); p = []; } }
  function fl() { if (list) { out.push("</" + list + ">"); list = null; } }
  L.forEach(function (l) {
    var m;
    if (!l.trim()) { fp(); fl(); return; }
    if ((m = l.match(/^(#{1,3})\s+(.*)/))) { fp(); fl(); var n = m[1].length + 1; out.push("<h" + n + ">" + inl(m[2]) + "</h" + n + ">"); return; }
    if ((m = l.match(/^\s*[-*]\s+(.*)/))) { fp(); if (list !== "ul") { fl(); out.push("<ul>"); list = "ul"; } out.push("<li>" + inl(m[1]) + "</li>"); return; }
    if ((m = l.match(/^\s*\d+\.\s+(.*)/))) { fp(); if (list !== "ol") { fl(); out.push("<ol>"); list = "ol"; } out.push("<li>" + inl(m[1]) + "</li>"); return; }
    fl(); p.push(l.trim());
  });
  fp(); fl();
  return out.join("");
}
function json(u) { return fetch(u, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(u); return r.json(); }); }
function post(name, data) {
  var b = new URLSearchParams(); b.append("form-name", name);
  Object.keys(data).forEach(function (k) { b.append(k, data[k]); });
  return fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: b.toString() }).then(function (r) { if (!r.ok) throw new Error("post"); });
}

/* ---------- données ---------- */
function prepare() {
  var used = {};
  F = arr(F).filter(function (f) { return f && f.publie === true && f.titre; }).map(function (f, i) {
    var s = slugify(f.titre) || "formation", n = s, k = 2;
    while (used[n]) n = s + "-" + k++;
    used[n] = 1; f.slug = n; f._i = i; return f;
  });
  R = arr(R).filter(function (a) { return a && a.nom && a.texte && +a.note >= 1 && +a.note <= 5; });
}
function revs(f) { var k = slugify(f.titre); return R.filter(function (a) { return slugify(a.formation) === k; }); }
function avg(list) { return list.length ? list.reduce(function (s, x) { return s + (+x.note); }, 0) / list.length : 0; }
function stars(v) { return '<span class="st" style="--v:' + v.toFixed(2) + '" role="img" aria-label="Note ' + v.toFixed(1).replace(".", ",") + ' sur 5">★★★★★</span>'; }
function offer(f) {
  var p = +f.prix || 0, o = +f.prix_barre || 0, end = f.fin_promo ? new Date(f.fin_promo + "T23:59:59") : null;
  var ok = o > p && (!end || end.getTime() > Date.now());
  return { p: p, o: ok ? o : 0, pct: ok ? Math.round((o - p) / o * 100) : 0, end: ok && end ? end : null };
}
function pr(f, withPromo) {
  var o = offer(f);
  return '<div class="pr"><span>' + (o.p > 0 ? eur(o.p) : "Gratuit") + "</span>" + (o.o ? "<s><span class=\"sr\" style=\"position:absolute;left:-9999px\">Ancien prix </span>" + eur(o.o) + '</s><span class="sv">−' + o.pct + " %</span>" : "") + "</div>" +
    (withPromo && o.end ? '<p class="promo">Tarif promotionnel jusqu’au ' + dt(o.end) + "</p>" : "");
}
function buy(f, label, cls) {
  var u = safeUrl(f.lien_achat), t = esc(label || f.texte_bouton || "Acheter");
  if (!u) return '<span class="btn off ' + (cls || "") + '" role="note">Bientôt disponible</span>';
  var gr = /^https:\/\/([\w-]+\.)?gumroad\.com\//i.test(u) ? ' data-gumroad-overlay-checkout="true"' : "";
  return '<a class="btn ' + (cls || "") + '" href="' + esc(u) + '" target="_blank" rel="noopener noreferrer"' + gr + ">" + t + AR + "</a>";
}
var covN = 0;
function seeded(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return function () { h += 0x6D2B79F5; var t = h; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
/* constellation posée sur une grille de cellules : le réseau (cortex) naît du tableur */
function art(f, h) {
  var R = seeded(f.titre || "x"), P = 50, pts = [], used = {}, ed = [], deg = [], id = ++covN, i, j;
  while (pts.length < 9) { var c = 1 + Math.floor(R() * 6), r = 1 + Math.floor(R() * 5), k = c + "," + r; if (!used[k]) { used[k] = 1; pts.push({ c: c, r: r, x: c * P + P / 2, y: r * P + P / 2, o: .55 + R() * .45 }); } }
  for (i = 1; i < pts.length; i++) { var b = 0, bd = 1e9; for (j = 0; j < i; j++) { var d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y) + R() * 14; if (d < bd) { bd = d; b = j; } } ed.push([i, b]); }
  for (i = 0; i < pts.length; i++) deg[i] = 0;
  ed.forEach(function (x) { deg[x[0]]++; deg[x[1]]++; });
  var a = 0; for (i = 1; i < pts.length; i++) if (deg[i] > deg[a]) a = i;
  var A = pts[a], v = (h > 230 && h < 300) ? "#7ff0de" : "#a99bff", o = "";
  o += '<svg class="art" viewBox="0 0 400 500" preserveAspectRatio="xMidYMid slice" aria-hidden="true">';
  o += '<defs><linearGradient id="cg' + id + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--c2)"/><stop offset="1" stop-color="' + v + '"/></linearGradient>';
  o += '<radialGradient id="cr' + id + '" cx="300" cy="130" r="330" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>';
  o += '<mask id="cm' + id + '"><rect width="400" height="500" fill="url(#cr' + id + ')"/></mask></defs>';
  o += '<g mask="url(#cm' + id + ')" stroke="#e8f1f5" stroke-opacity=".11" stroke-width="1">';
  for (i = 1; i < 8; i++) o += '<path d="M' + i * P + ' 0V500"/>';
  for (i = 1; i < 10; i++) o += '<path d="M0 ' + i * P + 'H400"/>';
  o += '</g><g stroke="var(--c)" stroke-opacity=".62" stroke-width="1.2" stroke-linecap="round">';
  ed.forEach(function (x) { o += '<path d="M' + pts[x[0]].x + ' ' + pts[x[0]].y + 'L' + pts[x[1]].x + ' ' + pts[x[1]].y + '"/>'; });
  o += '</g><g fill="var(--c)">';
  pts.forEach(function (p, n) { if (n !== a) o += '<circle cx="' + p.x + '" cy="' + p.y + '" r="3" fill-opacity="' + p.o.toFixed(2) + '"/>'; });
  o += '</g>';
  o += '<rect x="' + A.c * P + '" y="' + A.r * P + '" width="' + P + '" height="' + P + '" fill="var(--c)" fill-opacity=".14" stroke="url(#cg' + id + ')" stroke-width="1.6"/>';
  o += '<circle cx="' + A.x + '" cy="' + A.y + '" r="4.2" fill="var(--c2)"/>';
  o += '<rect x="' + (A.c * P + P - 3.5) + '" y="' + (A.r * P + P - 3.5) + '" width="7" height="7" fill="' + v + '" stroke="#060a10" stroke-width="1.5"/>';
  return o + "</svg>";
}
function cover(f) {
  if (safeUrl(f.couverture) || /^\/?images\//.test(f.couverture || "")) return '<div class="cov img"><img src="' + esc(f.couverture) + '" alt="Couverture de la formation ' + esc(f.titre) + '" loading="lazy" decoding="async" width="800" height="1000"></div>';
  var h = HUES[f.couleur] != null ? HUES[f.couleur] : HUES.or, t = f.titre || "", fs = t.length > 44 ? 7.8 : t.length > 28 ? 9.2 : 10.6;
  return '<div class="cov" style="--c:hsl(' + h + ' 66% 54%);--c2:hsl(' + h + ' 85% 74%);--g1:hsl(' + h + ' 62% 42% / .34)">' + art(f, h) +
    '<div class="in"><div class="top">' + MARK + "<span>" + esc(S.marque || "") + '</span></div><div class="ti"><b style="font-size:' + fs + 'cqw">' + esc(t) + '</b><div class="bot"><span>' + esc(f.categorie || "") + "</span><span>" + esc(f.niveau || "") + "</span></div></div></div></div>";
}
function card(f, d) {
  var r = revs(f);
  return '<article class="card rv" style="--d:' + (d || 0) + 's"><a class="tl" href="#/formation/' + f.slug + '" tabindex="-1" aria-hidden="true">' + cover(f) + (f.badge ? '<span class="bdg">' + esc(f.badge) + "</span>" : "") + "</a>" +
    '<p class="ct">' + esc(f.categorie || "") + '</p><h3><a href="#/formation/' + f.slug + '">' + esc(f.titre) + "</a></h3>" +
    '<p class="h">' + esc(f.accroche || "") + "</p>" +
    '<p class="mt">' + [f.niveau, f.duree].filter(Boolean).map(esc).join(" · ") + "</p>" +
    (r.length ? '<div class="rt">' + stars(avg(r)) + "<span>" + avg(r).toFixed(1).replace(".", ",") + " (" + r.length + " avis)</span></div>" : "") +
    '<div class="foot">' + pr(f) + '<a class="lnk" href="#/formation/' + f.slug + '">Découvrir<span class="sr" style="position:absolute;left:-9999px"> ' + esc(f.titre) + "</span></a></div></article>";
}
function acc(items, isMod) {
  return items.map(function (x, i) {
    var body = (x.description ? "<p>" + esc(x.description) + "</p>" : "") + (arr(x.lecons).length ? "<ul>" + x.lecons.map(function (l) { return "<li>" + esc(l) + "</li>"; }).join("") + "</ul>" : "") + (x.reponse ? md(x.reponse) : "");
    return '<details class="ac"><summary><span>' + (isMod ? "<small>Module " + (i + 1) + "</small>" : "") + esc(x.titre || x.question) + '</span><span class="pl" aria-hidden="true"></span></summary><div class="bd">' + body + "</div></details>";
  }).join("");
}

function socials(){
  var l=arr(S.reseaux).filter(function(x){return x&&x.nom&&safeUrl(x.url)});
  if(!l.length)return"";
  var ig='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".8" fill="currentColor"/></svg>';
  return '<div class="soc">'+l.map(function(x){return '<a class="btn ghost sm" href="'+esc(safeUrl(x.url))+'" target="_blank" rel="noopener noreferrer">'+(/instagram/i.test(x.nom)?ig:"")+esc(x.nom)+'<span class="sr"> (nouvel onglet)</span></a>'}).join("")+'</div>';
}
/* ---------- structure fixe ---------- */
function chrome() {
  var words = (S.marque || "").split(" ").filter(Boolean), art = words.length > 2 && /^(le|la|les|l['’])$/i.test(words[0]) ? 1 : 0, nm = words.slice(art);
  var txt = nm.length ? "<span>" + esc(nm[0]) + "</span>" + (nm[1] ? " <b>" + esc(nm.slice(1).join(" ")) + "</b>" : "") : "";
  var logo = '<a class="logo" href="#/" aria-label="' + (S.marque ? esc(S.marque) + " — accueil" : "Accueil") + '">' + MARK + txt + "</a>";
  $("#hd").innerHTML = '<div class="w bar">' + logo + '<button class="burger" id="bg" type="button" aria-expanded="false" aria-controls="nv" aria-label="Ouvrir le menu"><span></span><span></span></button><nav id="nv" aria-label="Navigation principale"><a href="#/">Accueil</a><a href="#/formations">Formations</a><a href="#/a-propos">À propos</a><a href="#/faq">Questions</a><a href="#/contact">Contact</a></nav></div>';
  $("#ft").innerHTML = '<div class="w ft"><div><div class="logo" style="margin-bottom:12px">' + (MARK + txt) + "</div><p>" + esc(S.pied_texte || "") + '</p></div><div><h4>Navigation</h4><a href="#/">Accueil</a><a href="#/formations">Formations</a><a href="#/a-propos">À propos</a><a href="#/faq">Questions fréquentes</a><a href="#/contact">Contact</a></div><div><h4>Informations</h4><a href="#/cgv">Conditions de vente</a><a href="#/mentions-legales">Mentions légales</a><a href="#/confidentialite">Confidentialité</a>' +
    arr(S.reseaux).filter(function (x) { return safeUrl(x.url); }).map(function (x) { return '<a href="' + esc(safeUrl(x.url)) + '" target="_blank" rel="noopener noreferrer">' + esc(x.nom) + "</a>"; }).join("") +
    '</div></div><div class="w cp">© ' + new Date().getFullYear() + (S.marque ? " " + esc(S.marque) : "") + ". Paiements traités par Gumroad.</div>";
}

/* ---------- pages ---------- */
function home() {
  var has = F.length, first = F.slice(0, 3);
  var vis = has ? '<div class="stack">' + first.map(function (f) { return '<a href="#/formation/' + f.slug + '" tabindex="-1" aria-hidden="true">' + cover(f) + "</a>"; }).join("") + "</div>"
    : '<div class="mono" aria-hidden="true">' + MARK.replace('class="mk"', 'class="mk big"') + '<p>Bientôt disponible</p></div>';
  var h = '<section class="hero"><canvas id="net" aria-hidden="true"></canvas><div class="w hg"><div><p class="eye">' + esc(S.hero_surtitre || "") + '</p><h1>' + String(S.hero_titre || S.marque).split("\n").map(function (l, i) { return '<span class="ln"><span style="--i:' + (i + 1) + '">' + em(l).replace(/(\S+-\S+)/g, '<span style="white-space:nowrap">$1</span>') + "</span></span>"; }).join("") + '</h1><p class="lead rv in" style="--d:.5s">' + esc(S.hero_texte || "") + '</p><div class="acts rv in" style="--d:.7s">' +
    (has ? '<a class="btn big" href="#/formations">Découvrir les formations' + AR + "</a>" : '<a class="btn big" href="#/contact">Me prévenir du lancement' + AR + "</a>") + '<a class="btn big ghost" href="#/a-propos">Le concept</a></div><ul class="tags"><li>Paiement unique</li><li>Sans abonnement</li><li>Accès immédiat</li></ul></div><div class="rv in" style="--d:.4s">' + vis + "</div></div></section>";
  var cat = '<section class="sec"><div class="w"><div class="sh"><div><p class="eye">01 · Catalogue</p><h2 class="rv">' + (has ? "Nos <em>formations</em>" : "Les formations <em>arrivent</em>") + "</h2></div>" + (has ? '<a class="lnk" href="#/formations">Voir tout le catalogue</a>' : "") + "</div>" +
    (has ? '<div class="grid">' + F.slice(0, 6).map(function (f, i) { return card(f, i * .08); }).join("") + "</div>" : '<div class="empty rv"><h3>Le catalogue est en préparation</h3><p>' + esc(S.vide_texte || "") + '</p><a class="btn" href="#/contact">Nous écrire' + AR + "</a></div>") + "</div></section>";
  var pil = arr(S.piliers).length ? '<section class="sec"><div class="w"><p class="eye">02 · Notre approche</p><div class="cols">' + S.piliers.map(function (p, i) { return '<div class="rv" style="--d:' + i * .1 + 's"><h3><em>' + (i + 1) + "</em>" + esc(p.titre) + "</h3><p>" + esc(p.texte) + "</p></div>"; }).join("") + "</div></div></section>" : "";
  var steps = '<section class="sec"><div class="w"><p class="eye">03 · Acheter</p><div class="cols"><div class="rv"><h3><em>1</em>Choisissez</h3><p>Chaque fiche détaille le programme, le niveau, les formats et le public visé.</p></div><div class="rv" style="--d:.1s"><h3><em>2</em>Payez en quelques clics</h3><p>Le bouton d’achat ouvre la fenêtre de paiement sécurisée de Gumroad.</p></div><div class="rv" style="--d:.2s"><h3><em>3</em>Recevez votre accès</h3><p>Gumroad vous transmet votre achat après le paiement.</p></div></div></div></section>';
  var abt = S.a_propos_texte ? '<section class="sec"><div class="w"><p class="eye">04 · À propos</p><div class="sh"><h2 class="rv">' + em(S.a_propos_titre || "À propos") + '</h2><a class="lnk" href="#/a-propos">En savoir plus</a></div></div></section>' : "";
  var rl = R.filter(function (a) { return F.some(function (f) { return slugify(f.titre) === slugify(a.formation); }); }).slice(-3).reverse();
  var rvw = rl.length ? '<section class="sec"><div class="w"><p class="eye">Avis</p><h2 class="rv" style="font-size:clamp(36px,5vw,56px)">Ils en <em>parlent</em></h2><div class="rvl c3">' + rl.map(function (r) { return '<figure class="rvi rv" style="margin:0">' + stars(+r.note) + "<p>“" + esc(r.texte) + "”</p><cite>" + esc(r.nom) + " · " + esc(r.formation) + "</cite></figure>"; }).join("") + "</div></div></section>" : "";
  var fq = arr(S.faq).length ? '<section class="sec"><div class="w"><div class="sh"><div><p class="eye">05 · Questions</p><h2 class="rv">Vos <em>questions</em></h2></div><a class="lnk" href="#/faq">Toutes les questions</a></div><div class="rv">' + acc(S.faq.slice(0, 4)) + "</div></div></section>" : "";
  var band = '<section class="band"><div class="w"><h2 class="rv">Une question ? <em>Écrivez-nous.</em></h2><a class="btn big" href="#/contact">Nous contacter' + AR + "</a>" + (socials() ? '<p class="micro" style="margin-top:26px">Retrouvez-nous aussi sur</p>' + socials() : "") + "</div></section>";
  return h + cat + pil + steps + abt + rvw + fq + band;
}
function catalogue() {
  var cats = [], nv = [], fm = [];
  F.forEach(function (f) { if (f.categorie && cats.indexOf(f.categorie) < 0) cats.push(f.categorie); if (f.niveau && nv.indexOf(f.niveau) < 0) nv.push(f.niveau); arr(f.formats).forEach(function (x) { if (x.nom && fm.indexOf(x.nom) < 0) fm.push(x.nom); }); });
  var head = '<div class="w"><div class="ph2"><p class="eye">Catalogue</p><h1>Toutes les <em>formations</em></h1><p class="sub">Recherchez par mot-clé, filtrez par catégorie, niveau ou format.</p></div>';
  if (!F.length) return head + '<div class="empty" style="margin-top:40px"><h3>Aucune formation pour le moment</h3><p>' + esc(S.vide_texte || "") + '</p><a class="btn" href="#/contact">Nous écrire' + AR + "</a></div></div>";
  function opts(a, all) { return '<option value="">' + all + "</option>" + a.map(function (x) { return '<option value="' + esc(x) + '"' + "" + ">" + esc(x) + "</option>"; }).join(""); }
  return head + '<div class="tools" role="search"><div><label class="l" for="q">Rechercher</label><input class="fld" id="q" type="search" placeholder="Un mot, un thème…" autocomplete="off" value="' + esc(ST.q) + '"></div>' +
    (nv.length > 1 ? '<div><label class="l" for="fn">Niveau</label><select class="fld" id="fn">' + opts(nv, "Tous") + "</select></div>" : "") +
    (fm.length > 1 ? '<div><label class="l" for="ff">Format</label><select class="fld" id="ff">' + opts(fm, "Tous") + "</select></div>" : "") +
    '<div><label class="l" for="fs">Trier par</label><select class="fld" id="fs"><option value="recent">Plus récentes</option><option value="asc">Prix croissant</option><option value="desc">Prix décroissant</option><option value="az">Ordre alphabétique</option></select></div>' +
    (cats.length > 1 ? '<div class="chips" role="group" aria-label="Catégories"><button type="button" data-cat="" aria-pressed="true">Toutes</button>' + cats.map(function (c) { return '<button type="button" data-cat="' + esc(c) + '" aria-pressed="false">' + esc(c) + "</button>"; }).join("") + "</div>" : "") + '</div><p class="cnt" id="cnt" aria-live="polite"></p><div class="grid" id="grid"></div></div>';
}
function listF() {
  var q = norm(ST.q).split(/\s+/).filter(Boolean);
  var r = F.filter(function (f) {
    if (ST.cat && f.categorie !== ST.cat) return false;
    if (ST.niveau && f.niveau !== ST.niveau) return false;
    if (ST.fmt && !arr(f.formats).some(function (x) { return x.nom === ST.fmt; })) return false;
    if (q.length) {
      var hay = norm([f.titre, f.categorie, f.accroche, f.resultat, f.description, arr(f.objectifs).join(" "), arr(f.modules).map(function (m) { return (m.titre || "") + " " + (m.description || "") + " " + arr(m.lecons).join(" "); }).join(" ")].join(" "));
      return q.every(function (t) { return hay.indexOf(t) > -1; });
    }
    return true;
  });
  var by = { recent: function (a, b) { return String(b.date || "").localeCompare(String(a.date || "")) || b._i - a._i; }, asc: function (a, b) { return a.prix - b.prix; }, desc: function (a, b) { return b.prix - a.prix; }, az: function (a, b) { return a.titre.localeCompare(b.titre, "fr"); } };
  return r.sort(by[ST.sort] || by.recent);
}
function paint() {
  var g = $("#grid"); if (!g) return;
  var r = listF();
  g.innerHTML = r.length ? r.map(function (f, i) { return card(f, Math.min(i, 6) * .06); }).join("") : '<div class="empty" style="grid-column:1/-1"><h3>Aucun résultat</h3><p>Aucune formation ne correspond à votre recherche.</p><button class="btn ghost" type="button" data-reset>Réinitialiser les filtres</button></div>';
  $("#cnt").textContent = r.length + (r.length > 1 ? " formations" : " formation");
  watch();
}
function video(u) {
  u = safeUrl(u); if (!u) return "";
  var m = u.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([\w-]{6,})/);
  if (m) return '<div class="vid"><iframe src="https://www.youtube-nocookie.com/embed/' + m[1] + '" title="Aperçu vidéo" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>';
  m = u.match(/vimeo\.com\/(?:video\/)?(\d+)/);
  if (m) return '<div class="vid"><iframe src="https://player.vimeo.com/video/' + m[1] + '" title="Aperçu vidéo" loading="lazy" allow="picture-in-picture" allowfullscreen></iframe></div>';
  if (/\.(mp4|webm)(\?|$)/i.test(u)) return '<div class="vid"><video controls preload="none" src="' + esc(u) + '"></video></div>';
  return '<p><a class="lnk" href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">Voir l’aperçu vidéo</a></p>';
}
function rateForm(name, f) {
  return '<form class="rf" id="rf" novalidate data-f="' + esc(f.titre) + '"><h3>Vous avez suivi cette formation ?</h3><p class="micro" style="margin:0">Votre avis sera relu avant publication.</p>' +
    '<fieldset class="rate"><legend class="l">Votre note</legend><div>' + [5, 4, 3, 2, 1].map(function (k) { return '<input type="radio" name="note" id="n' + k + '" value="' + k + '"><label for="n' + k + '" title="' + k + ' sur 5"><span aria-hidden="true">★</span><span class="sr" style="position:absolute;left:-9999px">' + k + " étoile" + (k > 1 ? "s" : "") + "</span></label>"; }).join("") + "</div></fieldset>" +
    '<label class="l" for="rn">Prénom</label><input class="fld" id="rn" name="nom" maxlength="40" autocomplete="given-name" required><label class="l" for="rt">Votre avis</label><textarea class="fld" id="rt" name="texte" maxlength="600" required></textarea>' +
    '<div class="hp" aria-hidden="true"><label>Ne pas remplir<input name="bot-field" tabindex="-1" autocomplete="off"></label></div>' +
    '<label class="chk"><input type="checkbox" name="ok" required><span>J’accepte que mon prénom et mon avis soient publiés sur ce site. <a href="#/confidentialite">Confidentialité</a></span></label><p class="msg" role="status"></p><button class="btn" type="submit">Envoyer mon avis</button></form>';
}
function cmpSheet(rows, ok) {
  var h = ["A", "B", "C", "D"].map(function (c) { return '<div class="cm-col">' + c + "</div>"; }).join("");
  rows.forEach(function (r) {
    if (r.span != null) { h += '<div class="cm-span ' + (r.c || "") + '" style="' + (r.s || "") + '">' + r.span + "</div>"; return; }
    r.cells.forEach(function (c, i) { var o = typeof c === "string" ? { t: c } : c; h += '<div class="' + (i ? "cm-num " : "") + (r.c || "") + " " + (o.c || "") + '" style="' + (o.s || "") + '">' + o.t + "</div>"; });
  });
  return '<div class="cm-sheet' + (ok ? " ok" : "") + '">' + h + "</div>";
}
function cmpGrid(a) { return '<div class="cm-g">' + a.map(function (x) { return '<div style="background:' + x[0] + '">' + x[1] + "</div>"; }).join("") + "</div>"; }
function cmp(f) {
  var t = f.comparateur, b, a, title, lead, hgt;
  if (t === "budget") {
    hgt = 410; title = "Votre budget, avant et après Excel"; lead = "Glissez le curseur : à gauche un tableau improvisé, à droite le même budget construit avec la méthode.";
    b = cmpSheet([{ span: "budget decembre??", s: 'font-family:"Comic Sans MS",cursive;background:#fff59d;font-size:14px' }, { cells: ["loyer", "650", "", ""] }, { cells: [{ t: "courses", s: "color:#2e6bd6;font-style:italic" }, { t: "280.5 €", s: "background:#ffd9d9" }, { t: "je crois", s: "font-size:10px" }, ""] }, { cells: ["transport", "~45", "", ""] }, { cells: ["netflix + spotify", "13,99", "", ""] }, { cells: [{ t: "sorties", s: "text-transform:uppercase" }, { t: "env 120", s: "background:#d9f2d9" }, "", ""] }, { cells: ["épargne", { t: "?", s: "color:#999" }, "", ""] }, { cells: [{ t: "TOTAL", s: "font-weight:700" }, { t: "#REF!", c: "err" }, { t: "####", c: "err" }, ""] }, { span: "" }], 0);
    a = cmpSheet([{ span: "Budget mensuel · décembre 2026", c: "title" }, { c: "hd", cells: ["Poste", "Prévu", "Réel", "Écart"] }, { cells: ["Loyer", "650 €", "650 €", "0 €"] }, { cells: ["Courses", "300 €", "280,50 €", { t: "+19,50 €", c: "pos" }] }, { cells: ["Transport", "60 €", "45 €", { t: "+15 €", c: "pos" }] }, { cells: ["Abonnements", "25 €", "13,99 €", { t: "+11,01 €", c: "pos" }] }, { cells: ["Sorties", "100 €", "120 €", { t: "−20 €", c: "neg" }] }, { cells: ["Épargne", "200 €", "200 €", "0 €"] }, { c: "tot", cells: ["Total", "1 335 €", "1 309,49 €", { t: "+25,51 €", c: "pos" }] }], 1);
  } else if (t === "profil") {
    hgt = 470; title = "Votre profil, avant et après la méthode"; lead = "Glissez le curseur : à gauche un profil improvisé, à droite un profil clair qui donne envie de s’abonner.";
    var k = [["#e3f1ee", "Conseil"], ["#e8edf2", "Coulisses"], ["#f3e6c9", "Preuve"]];
    b = '<div class="cm-prof"><div class="cm-top"><div class="cm-av"></div><div><b>mon_business_officiel2</b><small>Dernière publication : il y a longtemps</small></div></div><div class="cm-bio">Bienvenue 😊 DM pour commander</div><div class="cm-hl"></div>' + cmpGrid([["#ddd", "photo floue"], ["#f4c7c3", "promo !!!"], ["#cfe3f1", "repost"], ["#e9e2b8", "?"], ["#d8d8d8", "capture"], ["#f1d3e8", "bonne journée"], ["#c9e8cf", "photo sombre"], ["#e4e4e4", "vidéo coupée"], ["#f2e0c4", "nouveau !"]]) + "</div>";
    a = '<div class="cm-prof"><div class="cm-top"><div class="cm-av" style="background:#0b8577"></div><div><b>Atelier Lumière · bougies</b><small>Artisanat · exemple fictif</small></div></div><div class="cm-bio"><b>J’aide les débutants à…</b> Conseils, coulisses et preuves, chaque semaine. <span class="cm-pb">Lien en bio</span></div><div class="cm-hl"><i>Offres</i><i>Avis</i><i>Coulisses</i><i>FAQ</i></div>' + cmpGrid(k.concat(k, k)) + "</div>";
  } else return "";
  return '<section id="avant-apres" class="cm-sec"><h2>' + esc(title) + '</h2><p class="cm-lead">' + esc(lead) + '</p><div class="cmp" style="--p:50%;height:' + hgt + 'px" role="group" aria-label="Comparateur avant et après"><div class="cm-l">' + b + '</div><div class="cm-l cm-after" aria-hidden="true">' + a + '</div><span class="cm-chip cm-cb">Avant</span><span class="cm-chip cm-ca">Après</span><div class="cm-cut"><div class="cm-knob" aria-hidden="true">‹ ›</div></div><span class="cm-hint">Glissez</span><input class="cmpr" type="range" min="0" max="100" value="50" aria-label="Position du comparateur : de avant (0) à après (100)"></div><p class="micro">Illustration fictive : aucun résultat chiffré n’est promis.</p></section>';
}
function product(f) {
  var r = revs(f), o = offer(f), mods = arr(f.modules), obj = arr(f.objectifs), fm = arr(f.formats), img = arr(f.apercu_images).filter(function (x) { return x && x.image; }), vid = video(f.apercu_video);
  var rel = F.filter(function (x) { return x !== f; }).sort(function (a, b) { return (b.categorie === f.categorie) - (a.categorie === f.categorie); }).slice(0, 2);
  var sec = [];
  if (f.comparateur === "budget" || f.comparateur === "profil") sec.push(["avant-apres", "Avant / Après"]);
  if (f.description) sec.push(["desc", "Présentation"]); if (mods.length) sec.push(["programme", "Programme"]); if (img.length || vid) sec.push(["apc", "Aperçu"]); sec.push(["avis", "Avis"]);
  var dist = [5, 4, 3, 2, 1].map(function (k) { var c = r.filter(function (x) { return +x.note === k; }).length; return '<div style="display:flex;gap:10px;align-items:center;font-size:12px;color:var(--mut)">' + k + '★<span style="flex:1;height:5px;background:var(--ln);border-radius:9px;overflow:hidden"><i style="display:block;height:100%;width:' + (r.length ? c / r.length * 100 : 0) + '%;background:var(--g)"></i></span>' + c + "</div>"; }).join("");
  var trust = '<ul class="tb"><li>Paiement sécurisé par Gumroad</li>' + (S.garantie ? "<li>" + esc(S.garantie) + "</li>" : "") + "</ul>";
  var html = '<div class="pg"><div class="w pd"><div><a class="back" href="#/formations">← Toutes les formations</a><p class="eye">' + esc(f.categorie || "Formation") + (f.badge ? " · " + esc(f.badge) : "") + "</p><h1>" + esc(f.titre) + "</h1>" +
    (r.length ? '<div class="rt">' + stars(avg(r)) + "<span>" + avg(r).toFixed(1).replace(".", ",") + " · " + r.length + " avis</span></div>" : "") +
    '<p class="lead" style="margin-bottom:0">' + esc(f.accroche || "") + "</p>" + (f.resultat ? '<p class="out">' + esc(f.resultat) + "</p>" : "") + '<div class="pbx">' + pr(f, true) + '</div><div id="cta">' + buy(f, "", "big") + "</div>" + trust +
    '<div class="meta">' + (f.niveau ? "<div><span>Niveau</span><b>" + esc(f.niveau) + "</b></div>" : "") + (f.duree ? "<div><span>Durée</span><b>" + esc(f.duree) + "</b></div>" : "") + (mods.length ? "<div><span>Modules</span><b>" + mods.length + "</b></div>" : "") + (fm.length ? "<div><span>Formats</span><b>" + fm.map(function (x) { return esc(x.nom); }).join(", ") + "</b></div>" : "") + "</div></div><div>" + cover(f) + "</div></div>" +
    '<div class="sub-nav"><div class="w" role="navigation" aria-label="Sections de la fiche">' + sec.map(function (s) { return '<button type="button" data-scroll="' + s[0] + '">' + s[1] + "</button>"; }).join("") + "</div></div>" +
    '<div class="w nb">';
  if (f.comparateur) html += cmp(f);
  if (f.description) html += '<section id="desc"><h2>Présentation</h2><div class="prose">' + md(f.description) + "</div></section>";
  if (obj.length) html += '<section><p class="eye">Objectifs pédagogiques</p><div class="learn">' + obj.map(function (l, i) { return '<div class="rv" style="--d:' + i * .06 + 's"><b>0' + (i + 1) + "</b><span>" + esc(l) + "</span></div>"; }).join("") + "</div></section>";
  if (mods.length) html += '<section id="programme"><p class="eye">Programme complet</p>' + acc(mods, 1) + "</section>";
  if (fm.length) html += '<section><p class="eye">Ce que vous recevez</p><div class="fm">' + fm.map(function (x) { return "<div><b>" + esc(x.nom) + "</b><span>" + esc(x.detail || "") + "</span></div>"; }).join("") + "</div></section>";
  if (img.length || vid) html += '<section id="apc"><p class="eye">Aperçu du contenu</p>' + vid + (img.length ? '<div class="gal">' + img.map(function (x) { return '<button type="button" data-lb="' + esc(x.image) + '" data-cap="' + esc(x.legende || "") + '" aria-label="Agrandir : ' + esc(x.legende || "aperçu") + '"><img src="' + esc(x.image) + '" alt="' + esc(x.legende || "Aperçu de la formation") + '" loading="lazy" decoding="async"></button>'; }).join("") + "</div>" : "") + "</section>";
  if (arr(f.pour).length || arr(f.pas_pour).length) html += '<section><p class="eye">Pour qui</p><div class="two"><div><h3>Oui, si…</h3><ul>' + arr(f.pour).map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul></div><div><h3>Pas pour vous, si…</h3><ul>" + arr(f.pas_pour).map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul></div></div></section>";
  html += '<section id="avis"><p class="eye">Avis</p><h2>Ce qu’en disent les <em>élèves</em></h2>' + (r.length ? '<div class="sum"><div><big>' + avg(r).toFixed(1).replace(".", ",") + "</big><div>" + stars(avg(r)) + '</div></div><div style="flex:1;min-width:200px">' + dist + '</div></div><div class="rvl">' + r.slice().reverse().map(function (a) { return '<figure class="rvi" style="margin:0">' + stars(+a.note) + "<p>“" + esc(a.texte) + "”</p><cite>" + esc(a.nom) + (a.date ? " · " + esc(new Date(a.date).toLocaleDateString("fr-FR", { month: "long", year: "numeric" })) : "") + "</cite></figure>"; }).join("") + "</div>" : '<p class="micro">Aucun avis pour le moment.</p>') + rateForm("avis", f) + "</section>";
  html += '<section class="cta rv"><h2>Prêt à <em>commencer</em> ?</h2>' + pr(f, true).replace('<div class="pr">', '<div class="pr">') + buy(f, "", "big") + trust + "</section>";
  if (arr(S.faq).length) html += '<section style="margin-top:72px"><p class="eye">Questions</p>' + acc(S.faq) + "</section>";
  html += "</div>";
  if (rel.length) html += '<section class="w" style="padding-bottom:40px"><p class="eye">À découvrir aussi</p><div class="grid rel">' + rel.map(function (x, i) { return card(x, i * .08); }).join("") + "</div></section>";
  html += "</div>";
  return html;
}
function about() {
  var body = '<div class="prose">' + md(S.a_propos_texte || "") + '</div>' + (safeUrl(S.a_propos_photo) || /^\/?images\//.test(S.a_propos_photo || "") ? "" : "");
  var img = S.a_propos_photo ? '<img class="ab-img" src="' + esc(S.a_propos_photo) + '" alt="' + esc(S.a_propos_photo_alt || "Portrait") + '" loading="lazy">' : "";
  return '<div class="w"><div class="ph2"><p class="eye">À propos</p><h1>' + em(S.a_propos_titre || "À propos") + '</h1></div><div class="about' + (img ? " ph" : "") + '" style="margin-top:34px"><div>' + body + '<div class="acts" style="margin-top:28px"><a class="btn" href="#/formations">Voir les formations' + AR + '</a><a class="btn ghost" href="#/contact">Nous contacter</a></div>' + socials() + '</div>' + img + "</div></div>";
}
function faqPage() { return '<div class="w"><div class="ph2"><p class="eye">Aide</p><h1>Questions <em>fréquentes</em></h1></div><div style="margin-top:34px;max-width:820px">' + acc(arr(S.faq)) + '</div><p class="micro" style="margin-top:28px">Vous ne trouvez pas la réponse ? <a class="lnk" href="#/contact">Écrivez-nous</a>.</p></div>'; }
function contact() {
  var m = S.email_contact;
  return '<div class="w"><div class="ph2"><p class="eye">Contact</p><h1>Une question ? <em>Écrivez-nous</em></h1><p class="sub">Une question sur une formation, un achat ou un accès ? Écrivez-nous.</p></div><div class="ctc" style="margin-top:36px"><div>' + (m ? '<p class="l">E-mail</p><p><a class="lnk" href="mailto:' + esc(m) + '">' + esc(m) + "</a></p>" : "") + (socials() ? '<p class="l" style="margin-top:22px">Réseaux</p>' + socials() : "") + (S.contact_texte ? "<div class=\"prose\">" + md(S.contact_texte) + "</div>" : "") + '</div><form class="rf" id="cf" novalidate><h3>Envoyer un message</h3><label class="l" for="cn">Nom</label><input class="fld" id="cn" name="nom" maxlength="80" autocomplete="name" required><label class="l" for="ce">E-mail</label><input class="fld" id="ce" name="email" type="email" maxlength="120" autocomplete="email" required><label class="l" for="cm">Message</label><textarea class="fld" id="cm" name="message" maxlength="2000" required></textarea><div class="hp" aria-hidden="true"><label>Ne pas remplir<input name="bot-field" tabindex="-1" autocomplete="off"></label></div><label class="chk"><input type="checkbox" name="ok" required><span>J’accepte que ces informations soient utilisées pour répondre à ma demande. <a href="#/confidentialite">Confidentialité</a></span></label><p class="msg" role="status"></p><button class="btn" type="submit">Envoyer le message</button></form></div></div>';
}
function legal(k, t) { return '<div class="w"><div class="ph2"><p class="eye">Informations légales</p><h1>' + esc(t) + '</h1></div><div class="prose" style="margin-top:30px">' + md(LG[k] || "") + "</div></div>"; }
function nf() { return '<div class="err"><h1>Page introuvable</h1><p>Cette page n’existe pas ou n’est plus disponible.</p><a class="btn" href="#/">Retour à l’accueil</a></div>'; }

/* ---------- fond « réseau de neurones » (accueil) ---------- */
function net() {
  var c = $("#net"); if (!c || !c.getContext) return;
  var ctx = c.getContext("2d"), still = window.matchMedia && matchMedia("(prefers-reduced-motion:reduce)").matches, W = 0, H = 0, P = [], mx = -999, my = -999;
  function size() {
    var r = c.parentNode.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2); W = r.width; H = r.height;
    c.width = W * d; c.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0);
    var n = Math.round(Math.min(70, Math.max(24, W * H / 15000)));
    while (P.length < n) P.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .28, vy: (Math.random() - .5) * .28, r: Math.random() * 1.3 + .8 });
    P.length = n;
  }
  function draw() {
    if (!c.isConnected) return;
    var vis = document.hidden ? false : c.getBoundingClientRect().bottom > 0;
    if (vis) {
      ctx.clearRect(0, 0, W, H);
      var D = Math.min(150, W / 4 + 40), i, j, p, q, dx, dy, d;
      for (i = 0; i < P.length; i++) {
        p = P[i];
        if (!still) { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; }
        for (j = i + 1; j < P.length; j++) { q = P[j]; dx = p.x - q.x; dy = p.y - q.y; d = Math.sqrt(dx * dx + dy * dy); if (d < D) { ctx.strokeStyle = "rgba(47,212,192," + ((1 - d / D) * .32).toFixed(3) + ")"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke(); } }
        dx = p.x - mx; dy = p.y - my; d = Math.sqrt(dx * dx + dy * dy);
        if (d < 170) { ctx.strokeStyle = "rgba(169,155,255," + ((1 - d / 170) * .5).toFixed(3) + ")"; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(mx, my); ctx.stroke(); }
        ctx.fillStyle = d < 170 ? "rgba(169,155,255,.95)" : "rgba(127,240,222,.8)"; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.2832); ctx.fill();
      }
    }
    if (!still) requestAnimationFrame(draw);
  }
  size(); draw();
  window.addEventListener("resize", function () { if (c.isConnected) { size(); if (still) draw(); } });
  if (window.matchMedia && matchMedia("(pointer:fine)").matches) window.addEventListener("pointermove", function (e) { var r = c.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; }, { passive: true });
}

/* ---------- routeur ---------- */
function setMeta(t, d) { document.title = t; var m = $('meta[name="description"]'); if (m && d) m.setAttribute("content", d); }
function route() {
  var p = location.hash.replace(/^#\/?/, "").split("?")[0].split("/"), v = p[0] || "home", html, title = (S.marque ? S.marque + " — " : "") + "Formations en ligne", desc = S.hero_texte, f = null;
  if (v === "home") html = home();
  else if (v === "formations") { html = catalogue(); title = "Formations" + S.suffix; }
  else if (v === "formation") { f = F.filter(function (x) { return x.slug === decodeURIComponent(p[1] || ""); })[0]; if (f) { html = product(f); title = f.titre + S.suffix; desc = f.accroche || f.resultat || desc; } else html = nf(); }
  else if (v === "a-propos") { html = about(); title = "À propos" + S.suffix; }
  else if (v === "faq") { html = faqPage(); title = "Questions fréquentes" + S.suffix; }
  else if (v === "contact") { html = contact(); title = "Contact" + S.suffix; }
  else if (v === "cgv") { html = legal("cgv", "Conditions générales de vente"); title = "Conditions de vente" + S.suffix; }
  else if (v === "mentions-legales") { html = legal("mentions", "Mentions légales"); title = "Mentions légales" + S.suffix; }
  else if (v === "confidentialite") { html = legal("confidentialite", "Politique de confidentialité"); title = "Confidentialité" + S.suffix; }
  else html = nf();
  main.innerHTML = '<div class="pg">' + html + "</div>";
  setMeta(title, desc);
  if (v === "home") net();
  window.scrollTo(0, 0);
  main.focus({ preventScroll: true });
  $$("#nv a").forEach(function (a) { var on = (a.getAttribute("href") === "#/" && v === "home") || a.getAttribute("href") === "#/" + v || (v === "formation" && a.getAttribute("href") === "#/formations"); if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  closeNav();
  var cta = $("#cta"), mb = $("#mbar");
  mb.classList.remove("on");
  if (f && cta) { mb.innerHTML = '<div class="w"><span class="t">' + esc(f.titre) + "</span>" + pr(f) + buy(f, "Acheter") + "</div>"; mb._f = true; } else { mb.innerHTML = ""; mb._f = false; }
  if (v === "formations") { ST.sort = ST.sort || "recent"; paint(); var fs = $("#fs"); if (fs) fs.value = ST.sort; var fn = $("#fn"); if (fn) fn.value = ST.niveau; var ff = $("#ff"); if (ff) ff.value = ST.fmt; $$("[data-cat]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-cat") === ST.cat)); }); }
  watch();
}
function loadGR() {
  if (window.__gr || !$("[data-gumroad-overlay-checkout]")) return;
  window.__gr = 1; var g = document.createElement("script"); g.src = "https://gumroad.com/js/gumroad.js"; g.async = true; document.body.appendChild(g);
}
function loadStats() {
  var t = String(S.analytics_token || "").trim();
  if (!/^[a-f0-9]{32}$/i.test(t)) return;
  var a = document.createElement("script"); a.defer = true; a.src = "https://static.cloudflareinsights.com/beacon.min.js"; a.setAttribute("data-cf-beacon", JSON.stringify({ token: t })); document.body.appendChild(a);
}
function watch() { loadGR(); $$(".rv:not(.in)").forEach(function (e) { if (io) io.observe(e); else e.classList.add("in"); }); }
function closeNav() { var n = $("#nv"), b = $("#bg"); if (n) n.classList.remove("open"); if (b) { b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-label", "Ouvrir le menu"); } $("#hd").classList.remove("op"); }

/* ---------- événements ---------- */
document.addEventListener("click", function (e) {
  var t = e.target, b;
  if ((b = t.closest("#bg"))) { var n = $("#nv"), o = !n.classList.contains("open"); n.classList.toggle("open", o); b.setAttribute("aria-expanded", String(o)); b.setAttribute("aria-label", o ? "Fermer le menu" : "Ouvrir le menu"); $("#hd").classList.toggle("op", o); return; }
  if ((b = t.closest("[data-cat]"))) { ST.cat = b.getAttribute("data-cat"); $$("[data-cat]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); paint(); return; }
  if (t.closest("[data-reset]")) { ST.q = ST.cat = ST.niveau = ST.fmt = ""; ST.sort = "recent"; route(); return; }
  if ((b = t.closest("[data-scroll]"))) { var el = document.getElementById(b.getAttribute("data-scroll")); if (el) el.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth", block: "start" }); return; }
  if ((b = t.closest("[data-lb]"))) { var d = $("#lb"), im = $("img", d); im.src = b.getAttribute("data-lb"); im.alt = b.getAttribute("data-cap") || "Aperçu"; $("p", d).textContent = b.getAttribute("data-cap") || ""; if (d.showModal) d.showModal(); return; }
  if (t.closest("#lb .x") || t.id === "lb") $("#lb").close();
});
document.addEventListener("input", function (e) { if (e.target.classList && e.target.classList.contains("cmpr")) { e.target.parentNode.style.setProperty("--p", e.target.value + "%"); e.target.parentNode.classList.add("used"); return; } if (e.target.id === "q") { ST.q = e.target.value; clearTimeout(input.t); input.t = setTimeout(paint, 120); } });
function input() {}
document.addEventListener("change", function (e) { var i = e.target.id; if (i === "fn") { ST.niveau = e.target.value; paint(); } else if (i === "ff") { ST.fmt = e.target.value; paint(); } else if (i === "fs") { ST.sort = e.target.value; paint(); } });
document.addEventListener("submit", function (e) {
  var f = e.target; if (f.id !== "rf" && f.id !== "cf") return;
  e.preventDefault();
  var msg = $(".msg", f), btn = $("button[type=submit]", f), d = {}, isR = f.id === "rf";
  function say(t, ok) { msg.textContent = t; msg.className = "msg " + (ok ? "ok" : "ko"); }
  var nom = f.nom.value.trim(), tx = (isR ? f.texte : f.message).value.trim();
  if (isR) { var n = f.querySelector("input[name=note]:checked"); if (!n) return say("Choisissez une note en étoiles.", 0); d.note = n.value; d.formation = f.getAttribute("data-f"); d.texte = tx; if (tx.length < 10) return say("Ajoutez quelques mots à votre avis.", 0); }
  else { d.email = f.email.value.trim(); d.message = tx; if (!/^\S+@\S+\.\S+$/.test(d.email)) return say("Indiquez une adresse e-mail valide.", 0); if (tx.length < 10) return say("Votre message est un peu court.", 0); }
  if (!nom) return say("Indiquez votre nom.", 0);
  if (!f.ok.checked) return say("Veuillez accepter le traitement de vos informations.", 0);
  d.nom = nom; d["bot-field"] = f["bot-field"].value;
  btn.disabled = true; say("Envoi en cours…", 1);
  post(isR ? "avis" : "contact", d).then(function () { f.reset(); say(isR ? "Merci ! Votre avis sera publié après relecture." : "Merci, votre message a bien été envoyé.", 1); toast("Message envoyé ✓"); })
    .catch(function () { say("L’envoi n’a pas abouti." + (S.email_contact ? " Vous pouvez nous écrire à " + S.email_contact + "." : " Réessayez plus tard."), 0); })
    .then(function () { btn.disabled = false; });
});
window.addEventListener("hashchange", route);
window.addEventListener("keydown", function (e) { if (e.key === "Escape") closeNav(); });
window.addEventListener("scroll", function () {
  var d = document.documentElement; $("#prog").style.width = (scrollY / ((d.scrollHeight - innerHeight) || 1) * 100) + "%";
  $("#hd").classList.toggle("sc", scrollY > 30);
  var c = $("#cta"), mb = $("#mbar"); mb.classList.toggle("on", !!(mb._f && c && c.getBoundingClientRect().bottom < 0));
}, { passive: true });
if (window.matchMedia && matchMedia("(pointer:fine)").matches) document.addEventListener("pointermove", function (e) { var h = $(".hero"); if (!h) return; var r = h.getBoundingClientRect(); h.style.setProperty("--mx", (e.clientX - r.left) + "px"); h.style.setProperty("--my", (e.clientY - r.top) + "px"); }, { passive: true });
if (window.IntersectionObserver) io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add("in"); io.unobserve(x.target); } }); }, { threshold: .08 });

/* ---------- démarrage ---------- */
function fail(t) { main.innerHTML = '<div class="err"><h1>Le site ne peut pas s’afficher</h1><p>' + t + "</p></div>"; }
if (location.protocol === "file:") {
  fail("Ce site charge ses données depuis des fichiers : il doit être ouvert depuis un hébergement (ou un serveur local), pas en double-cliquant sur index.html.");
} else {
  Promise.all([json("data/site.json"), json("data/legal.json"), json("data/formations.json"), json("data/avis.json")]).then(function (r) {
    S = r[0] || {}; LG = r[1] || {}; F = r[2].formations; R = r[3].avis;
    S.marque = S.marque || ""; S.suffix = S.marque ? " — " + S.marque : "";
    prepare(); chrome(); route(); loadStats();
  }).catch(function () { fail("Les données du site n’ont pas pu être chargées. Réessayez dans un instant."); });
}
})();
