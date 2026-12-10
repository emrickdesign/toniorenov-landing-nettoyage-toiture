/* Identifiants de clic Google (10/12/2026, Emrick, après le cas Patrice chez Tonio : Safari en navigation privée
   retire le gclid de l'adresse, la demande n'était rattachée à aucun clic). Voir potentieel-os, migration 0231.
   1. Garde 90 jours, dans ce navigateur, tous les paramètres d'arrivée d'un clic d'annonce (gclid, gbraid, wbraid,
      gad_source, utm…) : un rechargement ou un retour sur la page ne les perd plus. Une clé par compte Google Ads.
   2. Conversions améliorées : dès que le téléphone du formulaire est valide, il est donné à la balise Google, qui le
      hache (SHA-256) avant envoi. Google rattache ainsi la demande au clic même quand le gclid a disparu. */
(function (w, d) {
  var K = 'pot_clic___AW__', url = {}, gp = {}, g = {};
  try { new URLSearchParams(location.search).forEach(function (v, k) { if (k && v && Object.keys(url).length < 40) url[k.slice(0, 60)] = v.slice(0, 300); }); } catch (e) {}
  try { g = JSON.parse(localStorage.getItem(K) || '{}') || {}; } catch (e) { g = {}; }
  if (!g.t || Date.now() - g.t > 90 * 864e5) g = {};
  if (url.gclid || url.gbraid || url.wbraid) { g = { t: Date.now(), p: url }; try { localStorage.setItem(K, JSON.stringify(g)); } catch (e) {} }
  gp = g.p || {};
  /* Cookies de la balise Google (_gcl_aw = gclid, _gcl_gb = gbraid), jamais sur potentieel.fr (domaine partagé entre clients) */
  function ck(k) {
    if (/(^|\.)potentieel\.fr$/.test(location.hostname)) return null;
    var n = k === 'gclid' ? '_gcl_aw' : k === 'gbraid' ? '_gcl_gb' : '';
    var m = n && d.cookie.match(new RegExp('(?:^|;\\s*)' + n + '=GCL\\.\\d+\\.([^;]+)'));
    return m ? m[1] : null;
  }
  w.potClic = function (k) { return url[k] || gp[k] || ck(k) || null; };          /* adresse, sinon gardé, sinon cookie */
  w.potGarde = function (k) { return url[k] ? null : (gp[k] || ck(k) || null); };   /* seulement ce qui ne vient pas de l'adresse */
  w.potUrl = function () { return Object.keys(url).length ? url : null; };
  w.potParams = function () { var o = {}, k; for (k in gp) o[k] = gp[k]; for (k in url) o[k] = url[k]; return Object.keys(o).length ? o : null; };
  function e164(t) {
    var c = String(t || '').replace(/[^\d+]/g, '');
    if (/^0[1-9]\d{8}$/.test(c)) return '+33' + c.slice(1);
    if (/^0033[1-9]\d{8}$/.test(c)) return '+' + c.slice(2);
    return /^\+[1-9]\d{7,14}$/.test(c) ? c : null;
  }
  var donne = '';
  function tel(e) {
    var el = e.target; if (!el || el.type !== 'tel') return;
    var n = e164(el.value); if (!n || n === donne || typeof w.gtag !== 'function') return;
    donne = n; w.gtag('set', 'user_data', { phone_number: n });
  }
  d.addEventListener('input', tel, true); d.addEventListener('change', tel, true);
})(window, document);
