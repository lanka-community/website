import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, test } from 'vite-plus/test';

const DOCS = 'src/content/docs';

const wordStart = (stem: string, flags = 'iu') => new RegExp(`(?<![\\p{L}\\p{N}])${stem}`, flags);
const wholeWord = (word: string) => new RegExp(`(?<![\\p{L}\\p{N}])${word}(?![\\p{L}\\p{N}])`, 'u');

const RETIRED: [term: string, use: string, pattern: RegExp][] = [
	['Aegis', 'nothing', wordStart('aegis')],
	['Офіцер', 'SL', wordStart('офіцер')],
	['Сержант', 'FTL', wordStart('сержант')],
	['Солдат', 'стрілець', wordStart('солдат')],
	['КС', 'PL', wholeWord('КС')],
	['TL', 'FTL', wholeWord('TL[0-9]?')],
	['рада доктрини', 'the feedback button', wordStart('рад\\p{L}* доктрин')],
	['CMD', 'PL', wholeWord('CMD')],
	['група підтримки', 'відділення підтримки', wordStart('груп\\p{L}* підтримки')],
	['мілсім', 'координація', wordStart('мілсім')],
	['файл', 'колона', wordStart('файл')],
	['FTL1, FTL2', 'FTL A, FTL B', wholeWord('FTL[12]')],
	['група 1, група 2', 'Alpha, Bravo', wordStart('груп\\p{L}* [12](?![\\p{N}])')],
];

const pages = readdirSync(DOCS, { recursive: true, encoding: 'utf8' })
	.filter((file) => /\.mdx?$/.test(file))
	.map((file) => ({ file, lines: readFileSync(join(DOCS, file), 'utf8').split('\n') }));

test.each(RETIRED)('the guide does not use "%s" (use %s instead)', (_term, _use, pattern) => {
	const hits = pages.flatMap(({ file, lines }) =>
		lines.flatMap((line, i) => (pattern.test(line) ? [`${file}:${i + 1}: ${line.trim()}`] : [])),
	);

	expect(hits).toEqual([]);
});
