// Export batch de l'éditeur de séries (série Portraits) en mode headless.
//
// Usage :
//   node export_carousel.js --script script_nbsp.txt --images DIR --out carrousel.zip \
//        [--editor /chemin/editeurs/editeur-series.html] [--dark 78]
//
// DIR contient s01.png|jpg … sNN (une image par slide, dans l'ordre, pas d'image
// pour le CTA). Le script :
//  - ouvre l'éditeur, choisit la série « portraits », passe en mode batch ;
//  - patche DANS LA PAGE (pas le fichier) le découpage des mots des titres et
//    des corps pour qu'il coupe sur les espaces normales uniquement : les
//    espaces insécables posées par nbsp.py tiennent alors les groupes ;
//  - colle le script, charge les images, attend qu'elles soient toutes prises ;
//  - laisse l'assombrissement à la valeur par défaut de l'éditeur (78 %) sauf --dark ;
//  - clique « Exporter » et enregistre le ZIP.
// La saturation est forcée à 100 % par le mode batch lui-même.
// En cas d'erreur « patch miss », l'éditeur a changé : relire les fonctions
// extractGreenWords / wrapBody / wrapAtSize / drawPortraitCover et adapter.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > -1 ? process.argv[i + 1] : d; };
const repo = path.resolve(__dirname, '../../../..');
const editor = path.resolve(arg('editor', path.join(repo, 'editeurs/editeur-series.html')));
const script = fs.readFileSync(arg('script'), 'utf8');
const imgDir = path.resolve(arg('images'));
const out = path.resolve(arg('out', 'carrousel.zip'));
const dark = arg('dark');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ acceptDownloads: true, viewport: { width: 1500, height: 1200 } });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  p.on('dialog', d => { console.log('DIALOG', d.message()); d.dismiss(); });
  await p.goto('file://' + editor, { waitUntil: 'networkidle' });
  await p.evaluate(() => {
    const re = (fn, a, b) => { const src = fn.toString(); if (!src.includes(a)) throw new Error('patch miss: ' + a); return src.split(a).join(b); };
    window.eval(re(extractGreenWords, 'part.trim().split(/\\s+/)', 'part.trim().split(/ +/)'));
    window.eval(re(wrapBody, 'para.split(/\\s+/)', 'para.split(/ +/)'));
    // Seul le CTA appelle wrapBody sans limite : l'éditeur coupe alors à 4 lignes et
    // la phrase signature disparaît (Bergomi, 21/12/2026). 7 lignes tiennent avant le filet.
    window.eval(re(wrapBody, 'maxLines||4', 'maxLines||7'));
    window.eval(re(wrapAtSize, 'para.split(/\\s+/)', 'para.split(/ +/)'));
    window.eval(re(drawPortraitCover, 'state.title.trim().split(/\\s+/)', 'state.title.trim().split(/ +/)'));
  });
  await p.evaluate(() => selectSerie('portraits'));
  await p.click('#t_batchmode');
  await p.fill('#batch_script', script);
  await p.click('#b_batch_parse');
  const inputs = await p.$$('#batch_slides [data-fileinput]');
  const files = fs.readdirSync(imgDir).filter(f => /^s\d+\.(png|jpe?g|webp)$/i.test(f)).sort();
  console.log('slides', inputs.length, 'images', files.length);
  if (files.length < inputs.length) throw new Error('il manque des images dans ' + imgDir);
  for (let i = 0; i < inputs.length; i++) await inputs[i].setInputFiles(path.join(imgDir, files[i]));
  await p.waitForFunction(() => batchSlides.every(s => s.img), null, { timeout: 60000 });
  if (dark !== undefined) await p.evaluate(v => { state.dark = v / 100; const el = document.getElementById('r_dark'); if (el) el.value = v; }, +dark);
  console.log(JSON.stringify(await p.evaluate(() => ({
    cta: batchCta && batchCta.title, dark: state.dark,
    titres: batchSlides.map(s => s.title.replace(/\u00a0/g, '_')) }))));
  await p.evaluate(() => document.fonts.ready);
  // Le CTA doit être rendu en entier : on arrête l'export plutôt que de couper sa fin.
  const nCta = await p.evaluate(() => batchCta ? wrapBody(ctx, batchCta.body, 1080 - 50 - 120 - 120, 99).length : 0);
  if (nCta > 7) throw new Error('CTA trop long : ' + nCta + ' lignes (7 au maximum), à raccourcir');
  const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 180000 }), p.click('#b_batch_export')]);
  await dl.saveAs(out);
  console.log(await p.textContent('#batch_progress'), '->', out);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
