// Creates Beetbox Pro in App Store Connect: subscription group with monthly + yearly (7-day trial) and the lifetime purchase.
// Idempotent: re-running skips what exists.   node tools/asc/products.mjs <review-screenshot.png> [--reshot]
// Prices set by the owner on 2026-12-25: 9.99 / 49.99 / 99.99, base territory USA, equalised elsewhere.
// Family Sharing on for yearly and lifetime (owner, 2026-12-25). It cannot be switched off again.
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import os from 'node:os';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { asc, BUNDLE_ID } from './client.mjs';

const SHOT = process.argv[2];
const RESHOT = process.argv.includes('--reshot');
if (!SHOT) throw new Error('usage: products.mjs <review-screenshot.png> [--reshot]');

const NOTE = 'Pro unlocks the Greenhouse garden and all of Night Soil, unlimited saved mixes, every mix as a song file, ' +
  'films without the Beetbox mark, and removes ads. Open Settings > Beetbox Pro, or tap a locked garden, to see the paywall.';

// name ≤ 30, description ≤ 45 (store/iap.md)
const L = {
  monthly: { 'en-US': ['Beetbox Pro Monthly', 'All gardens, no ads, billed monthly'], 'en-GB': ['Beetbox Pro Monthly', 'All gardens, no ads, billed monthly'],
    'de-DE': ['Beetbox Pro monatlich', 'Alle Gärten, werbefrei, monatlich'], 'fr-FR': ['Beetbox Pro mensuel', 'Tous les jardins, sans pub, au mois'],
    'es-ES': ['Beetbox Pro mensual', 'Todos los jardines, sin anuncios, al mes'], 'pl': ['Beetbox Pro miesięcznie', 'Wszystkie ogrody, bez reklam, co miesiąc'],
    'pt-BR': ['Beetbox Pro mensal', 'Todos os jardins, sem anúncios, por mês'] },
  yearly: { 'en-US': ['Beetbox Pro Yearly', 'All gardens, no ads, 7 days free'], 'en-GB': ['Beetbox Pro Yearly', 'All gardens, no ads, 7 days free'],
    'de-DE': ['Beetbox Pro jährlich', 'Alle Gärten, werbefrei, 7 Tage gratis'], 'fr-FR': ['Beetbox Pro annuel', 'Tous les jardins, 7 jours gratuits'],
    'es-ES': ['Beetbox Pro anual', 'Todos los jardines, 7 días gratis'], 'pl': ['Beetbox Pro rocznie', 'Wszystkie ogrody, 7 dni za darmo'],
    'pt-BR': ['Beetbox Pro anual', 'Todos os jardins, 7 dias grátis'] },
  lifetime: { 'en-US': ['Beetbox Pro Lifetime', 'All gardens, no ads, one payment'], 'en-GB': ['Beetbox Pro Lifetime', 'All gardens, no ads, one payment'],
    'de-DE': ['Beetbox Pro für immer', 'Alle Gärten, werbefrei, einmal zahlen'], 'fr-FR': ['Beetbox Pro à vie', 'Tous les jardins, un seul paiement'],
    'es-ES': ['Beetbox Pro para siempre', 'Todos los jardines con un solo pago'], 'pl': ['Beetbox Pro na zawsze', 'Wszystkie ogrody, jedna płatność'],
    'pt-BR': ['Beetbox Pro vitalício', 'Todos os jardins, pagamento único'] },
};
const SUBS = [
  { key: 'yearly', productId: 'com.beetbox.app.pro.yearly', name: 'Pro yearly', period: 'ONE_YEAR', level: 1, price: '49.99', trial: true, family: true },
  { key: 'monthly', productId: 'com.beetbox.app.pro.monthly', name: 'Pro monthly', period: 'ONE_MONTH', level: 2, price: '9.99', trial: false, family: false },
];
const LIFETIME = { key: 'lifetime', productId: 'com.beetbox.app.pro.lifetime', name: 'Pro lifetime', price: '99.99', family: true };

async function all(p) {
  const out = []; let next = p;
  while (next) {
    const r = await asc('GET', next);
    out.push(...r.data);
    next = r.links?.next ? r.links.next.replace(/^https:\/\/api\.appstoreconnect\.apple\.com(\/v1)?/, '') : null;
  }
  return out;
}

async function upload(createType, relName, relType, relId, fileName) {
  const bytes = readFileSync(SHOT);
  const res = (await asc('POST', `/${createType}`, { data: { type: createType, attributes: { fileName, fileSize: bytes.length },
    relationships: { [relName]: { data: { type: relType, id: relId } } } } })).data;
  for (const op of res.attributes.uploadOperations) {
    // Node's fetch stalls on Apple's object storage; curl does not.
    const tmp = path.join(os.tmpdir(), `asc-chunk-${process.pid}.bin`);
    writeFileSync(tmp, bytes.subarray(op.offset, op.offset + op.length));
    const hdrs = op.requestHeaders.flatMap(h => ['-H', `${h.name}: ${h.value}`]);
    const code = execFileSync('curl', ['-s', '-m', '300', '--retry', '3', '-o', os.devNull, '-w', '%{http_code}', '-X', op.method, ...hdrs, '--data-binary', '@' + tmp, op.url]).toString();
    if (code !== '200') throw new Error('upload ' + code);
  }
  await asc('PATCH', `/${createType}/${res.id}`, { data: { type: createType, id: res.id,
    attributes: { uploaded: true, sourceFileChecksum: createHash('md5').update(bytes).digest('hex') } } });
}

const app = (await asc('GET', `/apps?filter[bundleId]=${BUNDLE_ID}`)).data[0];
console.log('app', app.id);
const territories = (await all('/territories?limit=200')).map(t => t.id);

// ---- subscription group
let group = (await all(`/apps/${app.id}/subscriptionGroups`)).find(g => g.attributes.referenceName === 'Beetbox Pro');
if (!group) {
  group = (await asc('POST', '/subscriptionGroups', { data: { type: 'subscriptionGroups', attributes: { referenceName: 'Beetbox Pro' },
    relationships: { app: { data: { type: 'apps', id: app.id } } } } })).data;
  console.log('group created', group.id);
}
const gl = (await all(`/subscriptionGroups/${group.id}/subscriptionGroupLocalizations`)).map(l => l.attributes.locale);
for (const locale of Object.keys(L.yearly)) {
  if (gl.includes(locale)) continue;
  await asc('POST', '/subscriptionGroupLocalizations', { data: { type: 'subscriptionGroupLocalizations',
    attributes: { locale, name: 'Beetbox Pro' }, relationships: { subscriptionGroup: { data: { type: 'subscriptionGroups', id: group.id } } } } });
}

for (const p of SUBS) {
  let sub = (await all(`/subscriptionGroups/${group.id}/subscriptions`)).find(s => s.attributes.productId === p.productId);
  if (!sub) {
    sub = (await asc('POST', '/subscriptions', { data: { type: 'subscriptions',
      attributes: { name: p.name, productId: p.productId, subscriptionPeriod: p.period, groupLevel: p.level, familySharable: p.family, reviewNote: NOTE },
      relationships: { group: { data: { type: 'subscriptionGroups', id: group.id } } } } })).data;
    console.log(p.productId, 'created', sub.id);
  }
  const locs = (await all(`/subscriptions/${sub.id}/subscriptionLocalizations`)).map(l => l.attributes.locale);
  for (const [locale, [name, description]] of Object.entries(L[p.key])) {
    if (locs.includes(locale)) continue;
    await asc('POST', '/subscriptionLocalizations', { data: { type: 'subscriptionLocalizations',
      attributes: { locale, name, description }, relationships: { subscription: { data: { type: 'subscriptions', id: sub.id } } } } });
  }
  try {
    await asc('POST', '/subscriptionAvailabilities', { data: { type: 'subscriptionAvailabilities', attributes: { availableInNewTerritories: true },
      relationships: { subscription: { data: { type: 'subscriptions', id: sub.id } },
        availableTerritories: { data: territories.map(id => ({ type: 'territories', id })) } } } });
  } catch (e) { console.log(p.productId, 'availability:', e.message.slice(0, 120)); }
  const existing = await all(`/subscriptions/${sub.id}/prices?limit=200`);
  if (existing.length < 2) {
    const points = await all(`/subscriptions/${sub.id}/pricePoints?filter[territory]=USA&limit=200`);
    const base = points.find(x => x.attributes.customerPrice === p.price);
    if (!base) throw new Error(`no USA price point ${p.price}`);
    const eq = await all(`/subscriptionPricePoints/${base.id}/equalizations?limit=200&include=territory`);
    const targets = [{ id: base.id, territory: 'USA' }, ...eq.map(e => ({ id: e.id, territory: e.relationships.territory.data.id }))];
    let ok = 0;
    for (const t of targets) {
      try {
        await asc('POST', '/subscriptionPrices', { data: { type: 'subscriptionPrices', attributes: { preserveCurrentPrice: false },
          relationships: { subscription: { data: { type: 'subscriptions', id: sub.id } },
            subscriptionPricePoint: { data: { type: 'subscriptionPricePoints', id: t.id } },
            territory: { data: { type: 'territories', id: t.territory } } } } });
        ok++;
      } catch (e) { if (!/already|exists|409/i.test(e.message)) console.log(' price', t.territory, e.message.slice(0, 120)); }
    }
    console.log(p.productId, 'prices set in', ok, 'territories');
  }
  if (p.trial && (await all(`/subscriptions/${sub.id}/introductoryOffers?limit=200`)).length === 0) {
    let ok = 0;
    for (const t of territories) {
      try {
        await asc('POST', '/subscriptionIntroductoryOffers', { data: { type: 'subscriptionIntroductoryOffers',
          attributes: { duration: 'ONE_WEEK', offerMode: 'FREE_TRIAL', numberOfPeriods: 1 },
          relationships: { subscription: { data: { type: 'subscriptions', id: sub.id } }, territory: { data: { type: 'territories', id: t } } } } });
        ok++;
      } catch (e) { console.log(' trial', t, e.message.slice(0, 120)); }
    }
    console.log(p.productId, 'free trial in', ok, 'territories');
  }
  let shot = null;
  try { shot = (await asc('GET', `/subscriptions/${sub.id}/appStoreReviewScreenshot`)).data; } catch { /* none */ }
  if (shot && (RESHOT || shot.attributes?.assetDeliveryState?.state !== 'COMPLETE')) {
    await asc('DELETE', `/subscriptionAppStoreReviewScreenshots/${shot.id}`); shot = null;
  }
  if (!shot) { await upload('subscriptionAppStoreReviewScreenshots', 'subscription', 'subscriptions', sub.id, 'paywall.jpg'); console.log(p.productId, 'review screenshot uploaded'); }
  console.log(p.productId, 'state', (await asc('GET', `/subscriptions/${sub.id}`)).data.attributes.state);
}

// ---- lifetime (non-consumable)
{
  const p = LIFETIME;
  let iap = (await all(`/apps/${app.id}/inAppPurchasesV2?limit=200`)).find(x => x.attributes.productId === p.productId);
  if (!iap) {
    iap = (await asc('POST', '/v2/inAppPurchases', { data: { type: 'inAppPurchases',
      attributes: { name: p.name, productId: p.productId, inAppPurchaseType: 'NON_CONSUMABLE', reviewNote: NOTE, familySharable: p.family },
      relationships: { app: { data: { type: 'apps', id: app.id } } } } })).data;
    console.log(p.productId, 'created', iap.id);
  }
  const locs = (await all(`/v2/inAppPurchases/${iap.id}/inAppPurchaseLocalizations`)).map(l => l.attributes.locale);
  for (const [locale, [name, description]] of Object.entries(L.lifetime)) {
    if (locs.includes(locale)) continue;
    await asc('POST', '/inAppPurchaseLocalizations', { data: { type: 'inAppPurchaseLocalizations',
      attributes: { locale, name, description }, relationships: { inAppPurchaseV2: { data: { type: 'inAppPurchases', id: iap.id } } } } });
  }
  try {
    await asc('POST', '/inAppPurchaseAvailabilities', { data: { type: 'inAppPurchaseAvailabilities', attributes: { availableInNewTerritories: true },
      relationships: { inAppPurchase: { data: { type: 'inAppPurchases', id: iap.id } },
        availableTerritories: { data: territories.map(id => ({ type: 'territories', id })) } } } });
  } catch (e) { console.log(p.productId, 'availability:', e.message.slice(0, 120)); }
  let hasPrice = false;
  try { hasPrice = (await asc('GET', `/inAppPurchasePriceSchedules/${iap.id}/manualPrices?limit=1`)).data.length > 0; } catch { /* none */ }
  if (!hasPrice) {
    const points = await all(`/v2/inAppPurchases/${iap.id}/pricePoints?filter[territory]=USA&limit=200`);
    const base = points.find(x => x.attributes.customerPrice === p.price);
    if (!base) throw new Error(`no USA price point ${p.price}`);
    await asc('POST', '/inAppPurchasePriceSchedules', { data: { type: 'inAppPurchasePriceSchedules', relationships: {
        inAppPurchase: { data: { type: 'inAppPurchases', id: iap.id } },
        baseTerritory: { data: { type: 'territories', id: 'USA' } },
        manualPrices: { data: [{ type: 'inAppPurchasePrices', id: '${p0}' }] } } },
      included: [{ type: 'inAppPurchasePrices', id: '${p0}', attributes: { startDate: null },
        relationships: { inAppPurchasePricePoint: { data: { type: 'inAppPurchasePricePoints', id: base.id } } } }] });
    console.log(p.productId, 'price $' + p.price);
  }
  let shot = null;
  try { shot = (await asc('GET', `/v2/inAppPurchases/${iap.id}/appStoreReviewScreenshot`)).data; } catch { /* none */ }
  if (shot && (RESHOT || shot.attributes?.assetDeliveryState?.state !== 'COMPLETE')) {
    await asc('DELETE', `/inAppPurchaseAppStoreReviewScreenshots/${shot.id}`); shot = null;
  }
  if (!shot) { await upload('inAppPurchaseAppStoreReviewScreenshots', 'inAppPurchaseV2', 'inAppPurchases', iap.id, 'paywall.jpg'); console.log(p.productId, 'review screenshot uploaded'); }
  console.log(p.productId, 'state', (await asc('GET', `/v2/inAppPurchases/${iap.id}`)).data.attributes.state);
}
