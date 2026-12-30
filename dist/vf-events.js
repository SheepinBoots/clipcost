/* VidFare GoatCounter events. Cookie-free: nothing is stored in the browser.
 * Sends goatcounter.count({path, title, event:true}) for:
 *   newsletter-signup/<page>             end-of-page newsletter form submit
 *   newsletter-signup-inline/<page>      compact mid-guide newsletter form submit
 *   outbound/<vendor>/<page>             click to a vendor or deal page
 *   outbound-affiliate/<vendor>/<page>   same, when the link is an affiliate link
 *   sponsor-click/<slot>/<page>          sponsor link with no data-goatcounter-click
 *   partner-click/<partner>/<page>       click on a labelled Partner line (not a sponsor slot)
 *   advertise-cta/<cta>/<page>           /advertise/ or mailto with no data-goatcounter-click
 *   (count.js) sponsor-box-click, sponsor-out-<slug>, advertise-link-<location>
 *   campaign/<source>/<medium>/<campaign> landing with utm_* parameters
 * See docs/analytics.md. If count.js is blocked or not loaded, nothing happens
 * and links and forms work as normal. */
(function () {
  'use strict';
  if (!document.addEventListener) return;
  var HOSTS = {"ai.google.dev":"google-gemini-api","atlascloud.ai":"atlas-cloud","dev.meta.ai":"meta-model-api","dev.runway.com":"runway-api","docs.byteplus.com":"byteplus-modelark","docs.dev.runwayml.com":"runway-api","docs.x.ai":"xai-api","dreamina.capcut.com":"dreamina","fal.ai":"fal","genmagic.co":"genmagic","higgsfield.ai":"higgsfield","kling.ai":"kling-api","krea.ai":"krea-api","kreatorflow.ai":"kreatorflow","loopling.ai":"loopling","magnific.com":"magnific","martllm.com":"martllm","muapi.ai":"muapi","open.higgsfield.ai":"higgsfield-api","replicate.com":"replicate","runwayml.com":"runway","wavespeed.ai":"wavespeed"};
  var SITE = { 'vidfare.com': 1, 'www.vidfare.com': 1 };
  var me = document.currentScript || document.querySelector('script[data-vf-page]');
  function slug(s, n) {
    s = String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
    return s.slice(0, n || 60).replace(/-+$/, '');
  }
  function pageSlug() {
    if (me && me.getAttribute('data-vf-page')) return me.getAttribute('data-vf-page');
    var p = location.pathname.replace(/(index)?\.html$/, '').replace(/^\/+|\/+$/g, '');
    return slug(p.replace(/\//g, '-'), 80) || 'home';
  }
  var PAGE = pageSlug();
  function ready() {
    return !!(window.goatcounter && typeof window.goatcounter.count === 'function');
  }
  function send(path, title) {
    if (!ready()) return false;
    try { window.goatcounter.count({ path: path, title: title, event: true }); return true; }
    catch (e) { return false; }
  }
  function host(u) {
    var h = (u.hostname || '').toLowerCase();
    return h.indexOf('www.') === 0 ? h.slice(4) : h;
  }
  function vendor(u) {
    var h = host(u);
    if (HOSTS[h]) return HOSTS[h];
    var parts = h.split('.');
    for (var i = 1; i < parts.length - 1; i++) {
      var parent = parts.slice(i).join('.');
      if (HOSTS[parent]) return HOSTS[parent];
    }
    return slug(h) || 'unknown';
  }
  function modelOf(a) {
    if (a.getAttribute('data-vf-model')) return a.getAttribute('data-vf-model');
    var row = a.closest && a.closest('tr');
    var m = row && row.querySelector('a[href*="/models/"]');
    var hit = m && /\/models\/([a-z0-9-]+)\//.exec(m.getAttribute('href') || '');
    if (hit) return hit[1];
    hit = /^models-([a-z0-9-]+)$/.exec(PAGE);
    return hit ? hit[1] : '';
  }
  function onClick(ev) {
    if (ev.type === 'auxclick' && ev.button !== 1) return;
    var a = ev.target && ev.target.closest && ev.target.closest('a[href]');
    if (!a) return;
    // count.js binds data-goatcounter-click itself. A second count() would
    // double-count the sponsors box and the other /advertise/ links.
    if (a.getAttribute('data-goatcounter-click')) return;
    var u;
    try { u = new URL(a.href, location.href); } catch (e) { return; }
    var partner = a.getAttribute('data-vf-partner');
    if (!partner) {
      var partnerSlot = a.closest && a.closest('[data-partner]');
      if (partnerSlot) partner = partnerSlot.getAttribute('data-partner');
    }
    // Partner lines are affiliate links, but they get their own event so
    // they can be counted separately from sponsor-click and outbound-affiliate.
    if (partner) {
      var p = slug(partner) || 'unknown';
      send('partner-click/' + p + '/' + PAGE, 'Partner click: ' + p + ' on ' + PAGE);
      return;
    }
    var slot = a.closest('[data-sponsor]');
    var cta = a.getAttribute('data-vf-cta');
    var sponsor = a.getAttribute('data-vf-sponsor');
    // House open-spot ads link to /advertise/ and carry data-vf-sponsor="house-...".
    // Count them as sponsor-click so placements stay comparable. Other /advertise/
    // links (footer, compact is-open placeholders) stay advertise-cta.
    if (sponsor || (slot && !cta && u.pathname.replace(/\/$/, '') !== '/advertise')) {
      var s = sponsor || slug(slot && slot.getAttribute('data-sponsor')) || 'unknown';
      send('sponsor-click/' + s + '/' + PAGE, 'Sponsor click: ' + s + ' on ' + PAGE);
      return;
    }
    var toAdvertise = (u.protocol === 'http:' || u.protocol === 'https:') &&
      (SITE[host(u)] || host(u) === host(location)) && u.pathname.replace(/\/$/, '') === '/advertise';
    if (cta || toAdvertise) {
      cta = cta || (slot ? 'sponsor-slot-' + slug(slot.getAttribute('data-sponsor')) : (a.closest('footer') ? 'footer-link' : 'inline-link'));
      send('advertise-cta/' + slug(cta) + '/' + PAGE, 'Advertise CTA: ' + cta + ' on ' + PAGE);
      return;
    }
    if (u.protocol !== 'http:' && u.protocol !== 'https:') return;
    if (SITE[host(u)] || host(u) === host(location)) return;
    var v = a.getAttribute('data-vf-vendor') || vendor(u);
    var aff = a.getAttribute('data-vf-affiliate') === '1' ||
      (!slot && ((' ' + (a.getAttribute('rel') || '') + ' ').indexOf(' sponsored ') > -1 || u.searchParams.has('fpr')));
    var model = modelOf(a);
    var kind = aff ? 'outbound-affiliate' : 'outbound';
    send(kind + '/' + slug(v) + '/' + PAGE,
      (aff ? 'Affiliate click: ' : 'Outbound click: ') + v + (model ? ' (' + model + ')' : '') + ' on ' + PAGE);
  }
  function onSubmit(ev) {
    var f = ev.target;
    if (!f || f.tagName !== 'FORM') return;
    var kind = f.getAttribute('data-vf-event');
    if (kind === 'newsletter-signup-inline') {
      send('newsletter-signup-inline/' + PAGE, 'Inline newsletter sign-up submit on ' + PAGE);
      return;
    }
    if (kind !== 'newsletter-signup' && !f.hasAttribute('data-sv-form')) return;
    send('newsletter-signup/' + PAGE, 'Newsletter sign-up submit on ' + PAGE);
  }
  // FirstPromoter sub-ID: every Higgsfield affiliate link (fpr=rosana-6fd80f)
  // carries &fp_sid=<page slug>, the same slug this script sends in event paths.
  // The build writes it into the static markup (analytics.add_affiliate_sub_ids).
  // Links that page scripts build or replace at runtime (homepage table after
  // prices.json loads, calculator, project-budget planner) get it here: right
  // before a click or middle-click navigates, and whenever nodes are added.
  var HF_FPR = 'rosana-6fd80f';
  function withSubId(href) {
    if (!href || href.indexOf('fpr=') === -1) return href;
    var hashAt = href.indexOf('#');
    var base = hashAt === -1 ? href : href.slice(0, hashAt);
    var frag = hashAt === -1 ? '' : href.slice(hashAt);
    var qAt = base.indexOf('?');
    if (qAt === -1) return href;
    if (!/^https:\/\/([a-z0-9-]+\.)*higgsfield\.ai(\/|$|\?)/i.test(base.slice(0, qAt) + '?')) return href;
    var params = base.slice(qAt + 1).split('&');
    var hasFpr = false;
    for (var i = 0; i < params.length; i++) {
      var kv = params[i].split('=');
      if (kv[0] === 'fp_sid') return href;
      if (kv[0] === 'fpr' && kv[1] === HF_FPR) hasFpr = true;
    }
    if (!hasFpr) return href;
    return base + '&fp_sid=' + PAGE + frag;
  }
  function tagLink(a) {
    if (!a || !a.getAttribute) return;
    var href = a.getAttribute('href');
    var next = withSubId(href);
    if (next !== href) a.setAttribute('href', next);
  }
  function tagTree(node) {
    if (!node || node.nodeType !== 1) return;
    if (node.tagName === 'A') tagLink(node);
    var links = node.querySelectorAll && node.querySelectorAll('a[href*="fpr="]');
    if (links) for (var i = 0; i < links.length; i++) tagLink(links[i]);
  }
  function onNavigate(ev) {
    var a = ev.target && ev.target.closest && ev.target.closest('a[href]');
    if (a) tagLink(a);
  }
  document.addEventListener('click', onNavigate, true);
  document.addEventListener('auxclick', onNavigate, true);
  document.addEventListener('contextmenu', onNavigate, true);
  if (window.MutationObserver) {
    new MutationObserver(function (records) {
      for (var i = 0; i < records.length; i++) {
        var added = records[i].addedNodes;
        for (var j = 0; j < added.length; j++) tagTree(added[j]);
      }
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  tagTree(document.documentElement);

  document.addEventListener('click', onClick, true);
  document.addEventListener('auxclick', onClick, true);
  document.addEventListener('submit', onSubmit, true);

  // GoatCounter already records utm_campaign/utm_source from the page view
  // (count.js sends location.search). This extra event keeps utm_medium too.
  function campaign() {
    var q;
    try { q = new URLSearchParams(location.search); } catch (e) { return; }
    var c = slug(q.get('utm_campaign') || q.get('campaign'));
    if (!c) return;
    var src = slug(q.get('utm_source') || q.get('source') || q.get('ref') || 'none', 30) || 'none';
    var med = slug(q.get('utm_medium') || 'none', 30) || 'none';
    var tries = 0;
    (function go() {
      if (send('campaign/' + src + '/' + med + '/' + c, 'Campaign landing: ' + src + ' / ' + med + ' / ' + c + ' on ' + PAGE)) return;
      if (++tries < 40) setTimeout(go, 250);
    })();
  }
  campaign();
})();
