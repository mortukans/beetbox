// App Store listing for Beetbox 1.0.0 from store/fastlane/metadata (idempotent: creates or PATCHes).
//   node tools/asc/listing.mjs   → texts in 7 languages, categories, age rating, review contact + notes, release type
// Content rights and the final "Submit for Review" are left to the owner's explicit OK.
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { asc } from './client.mjs';

const APP = '6851346306';
const VERSION = '1.0.0';
const here = path.dirname(fileURLToPath(import.meta.url));
const META = path.join(here, '..', '..', 'store', 'fastlane', 'metadata');
const LOCALES = ['en-US', 'en-GB', 'de-DE', 'fr-FR', 'es-ES', 'pl', 'pt-BR'];
const read = (loc, f) => { const p = path.join(META, loc, `${f}.txt`); return existsSync(p) ? readFileSync(p, 'utf8').trim() : undefined; };

// Notes for review: the quoted block of store/review_notes.md.
const notesMd = readFileSync(path.join(here, '..', '..', 'store', 'review_notes.md'), 'utf8');
const NOTES = notesMd.split('\n').filter(l => l.startsWith('>')).map(l => l.replace(/^> ?/, '')).join('\n').trim();

for (const url of ['privacy.html', 'support.html', '']) {
  const ok = await fetch(`https://mortukans.github.io/beetbox/${url}`).then(r => r.ok).catch(() => false);
  if (!ok) throw new Error(`site page not reachable: ${url || 'index'}`);
}

let ver = (await asc('GET', `/apps/${APP}/appStoreVersions?filter[platform]=IOS&limit=5`)).data.find(v => v.attributes.appStoreState === 'PREPARE_FOR_SUBMISSION');
if (ver.attributes.versionString !== VERSION) {
  ver = (await asc('PATCH', `/appStoreVersions/${ver.id}`, { data: { type: 'appStoreVersions', id: ver.id, attributes: { versionString: VERSION } } })).data;
  console.log('version renamed to', VERSION);
}
await asc('PATCH', `/appStoreVersions/${ver.id}`, { data: { type: 'appStoreVersions', id: ver.id,
  attributes: { copyright: readFileSync(path.join(META, 'copyright.txt'), 'utf8').trim(), releaseType: 'AFTER_APPROVAL' } } });

const info = (await asc('GET', `/apps/${APP}/appInfos`)).data.find(i => (i.attributes.appStoreState ?? i.attributes.state) !== 'READY_FOR_DISTRIBUTION');
const vls = (await asc('GET', `/appStoreVersions/${ver.id}/appStoreVersionLocalizations?limit=50`)).data;

for (const locale of LOCALES) {
  const v = { description: read(locale, 'description'), keywords: read(locale, 'keywords'), promotionalText: read(locale, 'promotional_text'),
    supportUrl: read(locale, 'support_url'), marketingUrl: read(locale, 'marketing_url') };
  const i = { name: read(locale, 'name'), subtitle: read(locale, 'subtitle'), privacyPolicyUrl: read(locale, 'privacy_url') };
  // A first version has no "What's new" field.
  const vl = vls.find(l => l.attributes.locale === locale);
  if (vl) await asc('PATCH', `/appStoreVersionLocalizations/${vl.id}`, { data: { type: 'appStoreVersionLocalizations', id: vl.id, attributes: v } });
  else await asc('POST', '/appStoreVersionLocalizations', { data: { type: 'appStoreVersionLocalizations', attributes: { locale, ...v },
    relationships: { appStoreVersion: { data: { type: 'appStoreVersions', id: ver.id } } } } });
  // Adding a version language also adds the app-info language, so look again.
  const il = (await asc('GET', `/appInfos/${info.id}/appInfoLocalizations?limit=50`)).data.find(l => l.attributes.locale === locale);
  if (il) await asc('PATCH', `/appInfoLocalizations/${il.id}`, { data: { type: 'appInfoLocalizations', id: il.id, attributes: i } });
  else await asc('POST', '/appInfoLocalizations', { data: { type: 'appInfoLocalizations', attributes: { locale, ...i },
    relationships: { appInfo: { data: { type: 'appInfos', id: info.id } } } } });
  console.log(locale, 'texts set');
}

await asc('PATCH', `/appInfos/${info.id}`, { data: { type: 'appInfos', id: info.id, relationships: {
  primaryCategory: { data: { type: 'appCategories', id: 'MUSIC' } },
  secondaryCategory: { data: { type: 'appCategories', id: 'ENTERTAINMENT' } } } } });
console.log('categories: Music, Entertainment');

// Age rating (store/age_rating.md): nothing objectionable → 4+, AdMob ads → advertising = true (Apple rejects a mismatch).
{
  const decl = (await asc('GET', `/appInfos/${info.id}/ageRatingDeclaration`)).data;
  const skip = ['kidsAgeBand', 'ageRatingOverride', 'ageRatingOverrideV2', 'koreaAgeRatingOverride', 'developerAgeRatingInfoUrl', 'gracRatingClassificationNumber'];
  const attrs = Object.fromEntries(Object.keys(decl.attributes).filter(k => !skip.includes(k)).map(k => [k, typeof decl.attributes[k] === 'boolean' ? (k === 'advertising') : 'NONE']));
  for (let t = 0; t < 40; t++) {
    try { await asc('PATCH', `/ageRatingDeclarations/${decl.id}`, { data: { type: 'ageRatingDeclarations', id: decl.id, attributes: attrs } }); console.log('age rating answered (4+, advertising yes)'); break; }
    catch (e) {
      const bools = [...e.message.matchAll(/attribute '(\w+)'\. Expected a BOOLEAN/g)].map(m => m[1]);
      if (!bools.length) { console.log('age rating:', e.message.slice(0, 300)); break; }
      for (const k of bools) attrs[k] = k === 'advertising';
    }
  }
}

// Review contact: the same as the owner's other apps.
const uz = (await asc('GET', '/apps/6816056345/appStoreVersions?limit=1')).data[0];
const contact = (await asc('GET', `/appStoreVersions/${uz.id}/appStoreReviewDetail`)).data.attributes;
const rAttrs = { contactFirstName: contact.contactFirstName, contactLastName: contact.contactLastName, contactPhone: contact.contactPhone,
  contactEmail: contact.contactEmail, demoAccountRequired: false, notes: NOTES };
let rd = null;
try { rd = (await asc('GET', `/appStoreVersions/${ver.id}/appStoreReviewDetail`)).data; } catch { /* none yet */ }
if (rd) await asc('PATCH', `/appStoreReviewDetails/${rd.id}`, { data: { type: 'appStoreReviewDetails', id: rd.id, attributes: rAttrs } });
else await asc('POST', '/appStoreReviewDetails', { data: { type: 'appStoreReviewDetails', attributes: rAttrs, relationships: { appStoreVersion: { data: { type: 'appStoreVersions', id: ver.id } } } } });
console.log('review contact + notes set,', NOTES.length, 'chars');
