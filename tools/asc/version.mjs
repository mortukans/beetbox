// Creates (or updates) an App Store version with "What's New" in every language and attaches a build.
//   node tools/asc/version.mjs 1.0.1 6
import { asc } from './client.mjs';

const APP = '6851346306';
const [VERSION, BUILD] = process.argv.slice(2);
if (!VERSION || !BUILD) throw new Error('usage: version.mjs <version> <build>');

const WHATS_NEW = {
  'en-US': 'New in 1.0.1:\n• Beetbox now plays on iPad, full screen.\n• Gentle reminders: if your band waits a few days, it may say hi. You choose in Settings > Reminders.\n• Small fixes.',
  'de-DE': 'Neu in 1.0.1:\n• Beetbox läuft jetzt auch auf dem iPad, im Vollbild.\n• Sanfte Erinnerungen: Wartet deine Band ein paar Tage, meldet sie sich vielleicht. Du entscheidest unter Einstellungen > Erinnerungen.\n• Kleine Verbesserungen.',
  'fr-FR': 'Nouveau dans la 1.0.1 :\n• Beetbox fonctionne maintenant sur iPad, en plein écran.\n• Rappels discrets : si ton groupe attend quelques jours, il peut te faire signe. À toi de choisir dans Réglages > Rappels.\n• Petites corrections.',
  'es-ES': 'Novedades en 1.0.1:\n• Beetbox ya funciona en iPad, a pantalla completa.\n• Recordatorios suaves: si tu banda espera unos días, puede saludarte. Tú decides en Ajustes > Recordatorios.\n• Pequeñas mejoras.',
  'pl': 'Nowość w 1.0.1:\n• Beetbox działa teraz na iPadzie, na pełnym ekranie.\n• Delikatne przypomnienia: gdy zespół czeka kilka dni, może się odezwać. Ty decydujesz w Ustawienia > Przypomnienia.\n• Drobne poprawki.',
  'pt-BR': 'Novidades na 1.0.1:\n• O Beetbox agora roda no iPad, em tela cheia.\n• Lembretes suaves: se sua banda esperar alguns dias, ela pode dar um oi. Você decide em Ajustes > Lembretes.\n• Pequenas melhorias.',
};
WHATS_NEW['en-GB'] = WHATS_NEW['en-US'];

const versions = (await asc('GET', `/apps/${APP}/appStoreVersions?filter[platform]=IOS&limit=10`)).data;
let ver = versions.find(v => v.attributes.versionString === VERSION);
if (!ver) {
  ver = (await asc('POST', '/appStoreVersions', { data: { type: 'appStoreVersions',
    attributes: { platform: 'IOS', versionString: VERSION, releaseType: 'AFTER_APPROVAL', copyright: '2026 Martins Mortukans' },
    relationships: { app: { data: { type: 'apps', id: APP } } } } })).data;
  console.log('version created', VERSION, ver.id);
} else console.log('version exists', VERSION, ver.attributes.appStoreState);

const locs = (await asc('GET', `/appStoreVersions/${ver.id}/appStoreVersionLocalizations?limit=50`)).data;
for (const l of locs) {
  const text = WHATS_NEW[l.attributes.locale];
  if (!text) { console.log('no text for', l.attributes.locale); continue; }
  await asc('PATCH', `/appStoreVersionLocalizations/${l.id}`, { data: { type: 'appStoreVersionLocalizations', id: l.id, attributes: { whatsNew: text } } });
}
console.log("what's new set in", locs.length, 'languages');

const b = (await asc('GET', `/builds?filter[app]=${APP}&filter[version]=${BUILD}&limit=1`)).data[0];
if (!b) throw new Error('build not found');
await asc('PATCH', `/appStoreVersions/${ver.id}/relationships/build`, { data: { type: 'builds', id: b.id } });
console.log('build', BUILD, 'attached (' + b.attributes.processingState + ')');
console.log('VERSION_ID', ver.id);
