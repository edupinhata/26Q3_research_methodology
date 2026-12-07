import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';

// Publish only runtime assets; keep editing notes and tests in the repository.
const source = resolve('src/content/works/pre-projeto/apresentacao/reveal');
const destination = resolve('dist/slides/pre-projeto');
const assets = [
  'styles.css', 'interactions.js', 'app.js',
  'vendor/reveal/reset.css', 'vendor/reveal/reveal.css',
  'vendor/reveal/reveal.js', 'vendor/reveal/notes.js',
];
for (const asset of assets) {
  const target = resolve(destination, asset);
  await mkdir(dirname(target), { recursive: true });
  await copyFile(resolve(source, asset), target);
}
const html = await readFile(resolve(source, 'index.html'), 'utf8');
if (!html.includes('href="../main.pdf"')) throw new Error('Link de comparação com o PDF não encontrado.');
await writeFile(resolve(destination, 'index.html'), html.replaceAll('href="../main.pdf"', 'href="../../documents/works/apresentacao-pre-projeto.pdf"'));
await copyFile(resolve(source, 'vendor/reveal/LICENSE'), resolve(destination, 'vendor/reveal/LICENSE.txt'));
console.log('Reveal.js publicado em dist/slides/pre-projeto; PDF original mantido.');
