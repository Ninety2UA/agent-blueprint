// Checks on the built site (site/dist) for R1, R6, R7 and R8: every page has its own title and
// description, the sitemap lists every page, the Changelog states what the repository holds, the
// Kit stays out of the build, 404.html and llms.txt exist, and robots.txt names the sitemap. One more holds the script
// budget: islands hydrate on first interaction and nothing loads from another origin. The install
// surfaces show each tool's setup call, the home hero a command for each tool, and each skill page's
// Codex tab the name Codex's picker shows. CI runs these after `npm run build`; without a build the
// tests are skipped and say so.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

import { leadRoute } from '../src/components/docs/route.mjs';
import { getWorkflow } from '../src/components/workflow/workflow-data.mjs';
import { callSkill, SETUP_SKILL } from '../src/lib/naming.mjs';
import { findRepoRoot, getSiteData } from '../src/lib/site.mjs';

const root = findRepoRoot();
const dist = join(root, 'site', 'dist');
const skip = !existsSync(join(dist, 'index.html')) && 'site/dist is not built (run npm run build in site/)';
const site = getSiteData();

const decode = (s) =>
  s.replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n))).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
    .replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');

// Every page Astro wrote, by its URL path; redirect stubs (meta refresh) are not pages. Read on the
// first call (a skipped run never reads site/dist) and shared by the tests after it.
let built;
const pages = () => (built ??= readPages());

function readPages() {
  const out = [];
  const walk = (dir) => {
    for (const name of readdirSync(dir)) {
      const path = join(dir, name);
      if (statSync(path).isDirectory()) {
        if (!['_astro', 'pagefind'].includes(name)) walk(path);
      } else if (name.endsWith('.html')) {
        const html = readFileSync(path, 'utf8');
        if (/<meta http-equiv="refresh"/i.test(html)) continue;
        const rel = relative(dist, path).split(sep).join('/');
        const url = rel === 'index.html' ? '/' : rel.endsWith('/index.html') ? `/${rel.slice(0, -'index.html'.length)}` : `/${rel}`;
        const title = decode(html.match(/<title>([^<]*)<\/title>/)?.[1] ?? '');
        const description = decode(html.match(/<meta name="description" content="([^"]*)"/)?.[1] ?? '');
        out.push({ url, title, description, html });
      }
    }
  };
  walk(dist);
  return out;
}

const read = (path) => readFileSync(join(dist, path), 'utf8');

test("the home hero's third button copies the prompt that names the agent guide, and the hosted line follows it", { skip }, () => {
  const home = read('index.html');
  assert.match(home, /data-copy-from="agent-prompt"/);
  assert.match(home, /id="agent-prompt" hidden[^>]*>Read https:\/\/agent-blueprint\.dbenger\.com\/agent-blueprint\.md and install Agent Blueprint for me\.</);
  assert.match(home, /data-copy-display="Copy prompt for your agent"/);
  assert.match(home, /class="hero-also">Or run it as a <a href="\/hosted\/"/);
});

test('two pages never share a title or a description', { skip }, () => {
  const all = pages();
  for (const key of ['title', 'description']) {
    const seen = new Map();
    for (const p of all) seen.set(p[key], [...(seen.get(p[key]) ?? []), p.url]);
    const dupes = [...seen].filter(([, urls]) => urls.length > 1).map(([v, urls]) => `${v}: ${urls.join(', ')}`);
    assert.deepEqual(dupes, [], `pages sharing a ${key}`);
  }
});

test('titles name the page, then " · Agent Blueprint", with no dashes', { skip }, () => {
  for (const p of pages()) {
    assert.match(p.title, /^(.+ · )?Agent Blueprint\b/, p.url);
    assert.doesNotMatch(p.title, / [-–—] /, p.url);
  }
});

test('the sitemap lists every page except the 404, with the canonical URL', { skip }, () => {
  assert.ok(existsSync(join(dist, 'sitemap-index.xml')), 'no sitemap-index.xml');
  const index = read('sitemap-index.xml');
  const listed = new Set();
  for (const [, loc] of index.matchAll(/<loc>([^<]+)<\/loc>/g)) {
    const file = new URL(loc).pathname.slice(1);
    for (const [, url] of read(file).matchAll(/<loc>([^<]+)<\/loc>/g)) listed.add(url);
  }
  const expected = pages().filter((p) => p.url !== '/404.html').map((p) => `${site.siteUrl}${p.url}`);
  assert.deepEqual(expected.filter((u) => !listed.has(u)), [], 'pages missing from the sitemap');
  for (const p of pages().filter((x) => x.url !== '/404.html')) {
    const canonical = p.html.match(/<link rel="canonical" href="([^"]+)"/)?.[1];
    assert.equal(canonical, `${site.siteUrl}${p.url}`, p.url);
  }
});

test('robots.txt allows every crawler and names the sitemap index on the production origin', { skip }, () => {
  assert.ok(existsSync(join(dist, 'robots.txt')), 'no robots.txt');
  const lines = read('robots.txt').split('\n');
  assert.ok(lines.includes('User-agent: *'), lines.join('\n'));
  assert.ok(lines.includes('Allow: /'), lines.join('\n'));
  assert.ok(lines.includes(`Sitemap: ${site.siteUrl}/sitemap-index.xml`), lines.join('\n'));
});

test('the Changelog lists every README release, newest first, with its date', { skip }, () => {
  const html = read('changelog/index.html');
  const listed = [...html.matchAll(/data-release="([^"]+)"[^]*?<time[^>]* datetime="([^"]+)"/g)].map((m) => [m[1], m[2]]);
  assert.deepEqual(listed, site.releases.map((r) => [r.version, r.date]));
  assert.doesNotMatch(html, /The body for the GitHub release/);
});

// The Kit is the maintainer's media kit: `npm run dev` serves it, the production build never does.
test('the Kit page stays out of the build: no page, no link to it, not in llms.txt', { skip }, () => {
  assert.ok(!existsSync(join(dist, 'kit')), 'site/dist/kit/ was built');
  assert.ok(!existsSync(join(dist, 'media', 'readme-hero.gif')), 'the README GIF route of the Kit was built');
  for (const p of pages()) assert.doesNotMatch(p.html, /href="\/kit\/"/, `${p.url} links to /kit/`);
  assert.doesNotMatch(read('llms.txt'), /\/kit\//);
});

// Every animation plays on its own while it is on screen; no figure carries a pause, play or replay
// toggle. The big Play button stays, shown only when the browser refuses to start a video by itself,
// under reduced motion, or after the film ends.
test('no page has a pause toggle on its videos', { skip }, () => {
  const problems = [];
  for (const p of pages()) {
    if (/class="vf-toggle"/.test(p.html)) problems.push(`${p.url}: a vf-toggle`);
    if (/aria-label="Pause /.test(p.html)) problems.push(`${p.url}: a Pause button`);
  }
  assert.deepEqual(problems, []);
});

// The runner picks Claude Code first, and the figure's own command line names the picked host, so
// the drawing never shows a different tool from the command above it.
test('the runner starts on claude, in the command and in the figure', { skip }, () => {
  const runner = read('index.html').match(/<section class="sec runner"[\s\S]*?<\/section>/)?.[0] ?? '';
  const checked = [...runner.matchAll(/<button class="host"[^>]*aria-checked="true"[^>]*data-host="([^"]+)"/g)].map((m) => m[1]);
  assert.deepEqual(checked, ['claude']);
  assert.match(runner, /data-host-arg[^>]*>claude</);
  const figure = runner.match(/<figure class="vfig[^"]*in-runner[\s\S]*?<\/figure>/)?.[0] ?? '';
  assert.match(decode(figure), /run\.sh --host <tspan data-fig-host>claude<\/tspan> "Add CSV export"/, 'the figure does not draw the run.sh line for claude');
});

// The runner's host radios are the README install table's rows, in its order: the hosted option
// has no row there (KTD14), so it never becomes a host the runner drives.
test("the runner's host radios equal the README install table's rows", { skip }, () => {
  const runner = read('index.html').match(/<section class="sec runner"[\s\S]*?<\/section>/)?.[0] ?? '';
  const radios = [...runner.matchAll(/<button class="host"[^>]*role="radio"[^>]*data-host="([^"]+)"/g)].map((m) => m[1]);
  assert.deepEqual(radios, site.tools.map((t) => t.id));
  assert.equal(radios.length, site.counts.tools);
  assert.ok(!radios.includes('eve'), 'the hosted option is not a runner host');
});

// Workflow Fig. 1 is the development loop as a looping animation on its drawing sheet, with the
// README's six steps under it as the legend, each skill it names linked to its page.
test("the Workflow page's Fig. 1 plays the loop animation above the README's steps", { skip }, () => {
  const html = read('workflow/index.html');
  const fig = html.match(/<section class="wf-sec" id="loop"[\s\S]*?<\/section>/)?.[0] ?? '';
  assert.match(fig, /<figure[^>]*data-vfig/, 'Fig. 1 is not a video figure');
  assert.match(fig, /<video[^>]*\bloop\b[^>]*preload="none"[^>]*aria-label="Looping animation, no sound: [^"]+"/);
  assert.match(fig, /<source src="\/media\/loop-workflow\.mp4\?v=\w+" type="video\/mp4"/);
  assert.ok(existsSync(join(dist, 'media', 'loop-workflow.mp4')) && existsSync(join(dist, 'media', 'loop-workflow.jpg')), 'the loop or its poster is not in the build');
  const legend = fig.slice(fig.indexOf('</video>'));
  let at = 0;
  for (const step of getWorkflow().loop) {
    const next = legend.indexOf(`>${step.name}<`, at);
    assert.ok(next > at, `step ${step.n} ${step.name} is missing from the legend, or out of order`);
    at = next;
    for (const [, href] of step.html.matchAll(/href="([^"]+)"/g)) assert.ok(legend.includes(`href="${href}"`), `${step.name}: no link to ${href}`);
  }
});

// Videos and posters are requested with ?v= and the first 8 hex digits of the file's SHA-1, so a
// re-render gets a new URL and a browser's cached copy of the old render is never shown again. A
// poster is any <img> whose class list has vf-poster, and every srcset candidate of a <source>
// (Fig. 1's AVIF posters) counts as well; a poster that waits for the reader (ruling 47) is checked by
// its data-src and data-srcset too.
test('every video and poster URL carries the version of the file it points to', { skip }, () => {
  const version = (path) => createHash('sha1').update(readFileSync(join(root, 'site', 'public', path))).digest('hex').slice(0, 8);
  const problems = [];
  let seen = 0;
  for (const p of pages()) {
    // a tag's attributes, stepping over quoted values (a media query such as "(width >= 1200px)" holds a >)
    const tags = (name) => [...p.html.matchAll(new RegExp(`<${name}\\b(?:"[^"]*"|[^>"])*>`, 'g'))].map(([tag]) => tag);
    const attr = (tag, name) => tag.match(new RegExp(`\\s${name}="([^"]*)"`))?.[1];
    const urls = [
      ...tags('source').map((tag) => attr(tag, 'src')),
      ...tags('img').filter((tag) => (attr(tag, 'class') ?? '').split(/\s+/).includes('vf-poster')).flatMap((tag) => [attr(tag, 'src'), attr(tag, 'data-src')]),
      ...tags('source').flatMap((tag) => [attr(tag, 'srcset'), attr(tag, 'data-srcset')].flatMap((set) => (set ?? '').split(',').map((c) => c.trim().split(/\s+/)[0]))),
    ].filter((url) => url?.startsWith('/media/'));
    for (const url of urls) {
      seen += 1;
      const [path, query] = url.split('?');
      if (query !== `v=${version(path)}`) problems.push(`${p.url}: ${url}`);
    }
  }
  assert.ok(seen > 0, 'no video or poster URL found');
  assert.deepEqual(problems, []);
});

// Ruling 47: a poster that cannot be the page's largest paint is fetched only as the reader nears its
// figure. In each video box its <img> carries data-src and no src, and its AVIF <source> data-srcset and
// no srcset, so no lazy-load distance (Chrome's reaches far down the page on a slow phone connection)
// fetches it while the page loads; video-figures.ts sets them once the box is within a screen of the
// viewport. A <noscript> copy in the same box holds the real URLs, so the poster shows without
// JavaScript (KTD6), at the same size. The posters that can be a page's largest paint keep their plain
// lazy src: the film's, and Fig. 1 of /workflow/ and of /docs/project-files/ (the Hosted page's Fig. 1
// lays its eager poster outside the boxes).
const PLAIN_POSTERS = { '/': ['/media/film-1280.jpg'], '/workflow/': ['/media/loop-workflow.jpg'], '/docs/project-files/': ['/media/loop-setup.jpg'] };

test('a poster below the fold carries no URL a browser fetches until approached, and a no-JS copy beside it', { skip }, () => {
  const tags = (text, name) => [...text.matchAll(new RegExp(`<${name}\\b(?:"[^"]*"|[^>"])*>`, 'g'))].map(([tag]) => tag);
  const attr = (tag, name) => tag.match(new RegExp(`\\s${name}="([^"]*)"`))?.[1];
  const isPoster = (tag) => (attr(tag, 'class') ?? '').split(/\s+/).includes('vf-poster');
  const problems = [];
  const deferred = {};
  const plain = {};
  for (const p of pages()) {
    // each video box, from its opening tag to its video: the poster sits before the video
    for (const [box] of p.html.matchAll(/<div class="vf-media\b[^]*?<video\b/g)) {
      const fallbacks = box.match(/<noscript>[^]*?<\/noscript>/g) ?? [];
      const live = box.replace(/<noscript>[^]*?<\/noscript>/g, '');
      const posters = tags(live, 'img').filter(isPoster);
      if (!posters.length) continue;
      const [img] = posters;
      const where = `${p.url} ${attr(img, 'src') ?? attr(img, 'data-src')}`;
      if (posters.length > 1) problems.push(`${where}: ${posters.length} posters in one box`);
      if (attr(img, 'src')) {
        (plain[p.url] ??= []).push(attr(img, 'src').split('?')[0]);
        if (fallbacks.length) problems.push(`${where}: a plain poster needs no noscript copy`);
        continue;
      }
      (deferred[p.url] ??= []).push(attr(img, 'data-src')?.split('?')[0]);
      if (!attr(img, 'data-src')) problems.push(`${where}: neither src nor data-src`);
      if (!(Number(attr(img, 'width')) > 0 && Number(attr(img, 'height')) > 0)) problems.push(`${where}: no width and height`);
      const sources = tags(live, 'source').filter((t) => !attr(t, 'src'));
      for (const s of sources) if (attr(s, 'srcset') || !attr(s, 'data-srcset')) problems.push(`${where}: an AVIF source with a srcset, or without data-srcset`);
      if (fallbacks.length !== 1) {
        problems.push(`${where}: ${fallbacks.length} noscript copies`);
        continue;
      }
      const [copy] = tags(fallbacks[0], 'img').filter(isPoster);
      if (!copy) {
        problems.push(`${where}: the noscript copy has no poster`);
        continue;
      }
      if (attr(copy, 'src') !== attr(img, 'data-src')) problems.push(`${where}: the noscript copy shows ${attr(copy, 'src')}`);
      if (attr(copy, 'loading') !== 'lazy') problems.push(`${where}: the noscript copy is not lazy`);
      if (attr(copy, 'width') !== attr(img, 'width') || attr(copy, 'height') !== attr(img, 'height')) problems.push(`${where}: the noscript copy's size differs`);
      const copySets = tags(fallbacks[0], 'source').map((t) => attr(t, 'srcset'));
      if (copySets.join(' | ') !== sources.map((t) => attr(t, 'data-srcset')).join(' | ')) problems.push(`${where}: the noscript copy's AVIF differs`);
    }
  }
  assert.deepEqual(problems, []);
  assert.deepEqual(plain, PLAIN_POSTERS, 'only the posters that can be the largest paint keep a plain src');
  assert.ok((deferred['/'] ?? []).includes('/media/loop-review.jpg'), "the home page's review loop waits for the reader");
  assert.ok((deferred['/docs/getting-started/'] ?? []).length > 0, 'the getting-started figures wait for the reader');
});

test('404.html and llms.txt are built; llms.txt names every skill page', { skip }, () => {
  assert.ok(existsSync(join(dist, '404.html')), 'no 404.html');
  const llms = read('llms.txt');
  for (const s of site.skills) assert.ok(llms.includes(`(${site.siteUrl}/skills/${s.name}/)`), s.name);
});

// The script budget: React islands hydrate on first interaction (never client:load or client:idle),
// so no page downloads framework JavaScript on load, and no page pulls a script or a stylesheet
// from another origin.
test('islands hydrate on interaction; no page loads a script or stylesheet from another origin', { skip }, () => {
  const origin = new URL(site.siteUrl).origin;
  const attr = (tag, name) => tag.match(new RegExp(`\\s${name}="([^"]*)"`))?.[1];
  let islands = 0;
  const problems = [];
  for (const p of pages()) {
    for (const [tag] of p.html.matchAll(/<astro-island\b[^>]*>/g)) {
      islands += 1;
      const client = attr(tag, 'client');
      if (client !== 'interaction') problems.push(`${p.url}: an island with client="${client}"`);
    }
    for (const [tag] of p.html.matchAll(/<script\b[^>]*>/g)) {
      const src = attr(tag, 'src');
      if (src && new URL(src, site.siteUrl).origin !== origin) problems.push(`${p.url}: script ${src}`);
    }
    for (const [tag] of p.html.matchAll(/<link\b[^>]*>/g)) {
      const href = attr(tag, 'href');
      const rel = (attr(tag, 'rel') ?? '').toLowerCase().split(/\s+/);
      if (rel.includes('stylesheet') && href && new URL(href, site.siteUrl).origin !== origin) {
        problems.push(`${p.url}: stylesheet ${href}`);
      }
    }
  }
  assert.ok(islands > 0, 'no <astro-island> in the build: the header menu is one, so the pattern no longer matches');
  assert.deepEqual(problems, [], 'islands that hydrate before interaction, or scripts and stylesheets from another origin');
});

// One tab panel of a built page, by its id, as HTML.
function panel(html, id) {
  const start = html.indexOf(`role="tabpanel" id="${id}"`);
  assert.ok(start > 0, `no tab panel ${id}`);
  const end = html.indexOf('role="tabpanel"', start + 1);
  return html.slice(start, end === -1 ? undefined : end);
}

test("every Getting started tab shows how to call the setup skill in that tool", { skip }, () => {
  const html = read('docs/getting-started/index.html');
  for (const tool of site.tools) {
    const p = decode(panel(html, tool.id));
    const call = callSkill(site.tools, tool, SETUP_SKILL);
    assert.match(p, /<dt[^>]*>Set up your project<\/dt>/, tool.name);
    assert.ok(p.includes(tool.naming.syntax === null ? `"${call}"` : `data-copy="${call}"`), `${tool.name}: no ${call}`);
    assert.equal(p.includes('offers it right after install'), site.onboarding[tool.id] === SETUP_SKILL, tool.name);
    if (tool.section) assert.ok(p.includes(`href="#${tool.section.slug}"`), `${tool.name} does not link to its section`);
  }
  // the steps under the intro link to headings on the page
  const rail = html.match(/<ol class="gs-steps"[\s\S]*?<\/ol>/)?.[0];
  assert.ok(rail, 'no steps under the intro');
  for (const [, id] of rail.matchAll(/href="#([^"]+)"/g)) assert.ok(html.includes(`id="${id}"`), `no #${id} on the page`);
});

test('the home hero gives a command for each tool and for all of them; the closing gives each setup call', { skip }, () => {
  const html = read('index.html');
  for (const tool of site.tools) {
    const copy = leadRoute(tool.route, tool.commands).commands.join(' && ');
    assert.ok(decode(panel(html, `hero-${tool.id}`)).includes(`data-copy="${copy}"`), `${tool.name}: the hero does not copy ${copy}`);
  }
  assert.ok(decode(panel(html, 'hero-all')).includes(`data-copy="${site.allToolsCommand}"`), 'the all-tools panel copies the installer');
  const closing = decode(html.match(/<section class="sec closing"[\s\S]*?<\/section>/)[0]);
  for (const tool of site.tools) assert.ok(closing.includes(callSkill(site.tools, tool, SETUP_SKILL)), tool.name);
});

test("each skill page's Codex tab shows the name and line Codex's picker shows", { skip }, () => {
  for (const skill of site.skills.filter((s) => s.codex)) {
    const p = decode(panel(read(`skills/${skill.name}/index.html`), 'name-it-codex'));
    assert.ok(p.includes(`<b>${skill.codex.displayName}</b>`), `${skill.name}: no ${skill.codex.displayName}`);
    assert.ok(p.includes(skill.codex.shortDescription), skill.name);
    assert.ok(p.includes(`data-copy="$${skill.name}"`), `${skill.name}: the Codex call keeps its $`);
    assert.equal(p.includes('offers it right after install'), site.onboarding.codex === skill.name, skill.name);
  }
});

test('the install and setup loops sit where the placement map puts them, with one caption and alt text each', { skip }, () => {
  const figures = (path) => [...read(path).matchAll(/<figure class="vfig[^"]*"[\s\S]*?<\/figure>/g)].map(([f]) => ({
    src: f.match(/<source src="([^"?]+)/)?.[1],
    num: Number(f.match(/<b>Fig\. (\d+)<\/b>/)?.[1]),
    caption: f.match(/<b>Fig\. \d+<\/b>([\s\S]*?)<\/span>/)?.[1].trim(),
    alt: f.match(/<video[^>]*\saria-label="([^"]*)"/)?.[1],
    html: f,
  }));
  const where = (path, src) => figures(path).find((f) => f.src === src);
  const placements = [
    ['index.html', '/media/loop-install.mp4', 6],
    ['docs/getting-started/index.html', '/media/loop-install.mp4', 1],
    ['docs/getting-started/index.html', '/media/loop-setup.mp4', 2],
    ['docs/project-files/index.html', '/media/loop-setup.mp4', 1],
  ];
  const first = new Map();
  for (const [path, src, num] of placements) {
    const fig = where(path, src);
    assert.equal(fig?.num, num, `${path}: ${src}`);
    // every page reads the caption and text alternative from LOOPS, so a loop reads the same everywhere
    assert.ok(fig.caption && fig.alt?.startsWith('Looping animation, no sound: '), `${path}: ${src} has no caption or alt text`);
    const seen = first.get(src) ?? first.set(src, { ...fig, path }).get(src);
    assert.ok(fig.caption === seen.caption && fig.alt === seen.alt, `${path}: ${src} does not match its caption and alt text on ${seen.path}`);
  }
  const start = read('docs/getting-started/index.html');
  assert.ok(start.indexOf('id="set-up-your-project"') < start.indexOf('/media/loop-setup.mp4'), 'the setup loop comes after its heading');
  assert.ok(!/eight-tools\.[^"]*\.webp/.test(start), 'Getting started still shows the eight-tools diagram the install loop stands in for');
  for (const f of figures('docs/getting-started/index.html')) assert.match(f.html, /preload="none"/, f.src);
});

// The footer names who built Agent Blueprint and links his own site, on every page, once, as a plain followed link.
test('every page credits the maker in the footer with a link to his site', { skip }, () => {
  const problems = [];
  for (const p of pages()) {
    const footer = p.html.slice(p.html.lastIndexOf('<footer'));
    const links = [...footer.matchAll(/<a\b[^>]*href="https:\/\/dbenger\.com\/"[^>]*>([^<]*)<\/a>/g)];
    if (links.length !== 1 || links[0][1] !== 'Dominik Benger' || /\brel="[^"]*nofollow/.test(links[0][0])) problems.push(p.url);
    else if (!/Built by <a\b[^>]*>Dominik Benger<\/a>\./.test(footer)) problems.push(`${p.url}: the sentence`);
  }
  assert.deepEqual(problems, []);
});
