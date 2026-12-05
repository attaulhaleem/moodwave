import { describe, expect, it } from 'vitest';
import { paintColumn, parseHex, rampStep, type Range } from '#lib/charts/colormap.ts';

describe('rampStep', () => {
	it('picks the nearest of the six colours', () => {
		expect([0, 0.09, 0.11, 0.5, 0.95, 1].map(rampStep)).toEqual([0, 0, 1, 3, 5, 5]);
	});

	it('keeps levels outside 0 to 1 at the ends', () => {
		expect([-0.5, 1.5].map(rampStep)).toEqual([0, 5]);
	});
});

describe('parseHex', () => {
	it('reads a colour in six digits', () => {
		expect(parseHex(' #1b64be')).toEqual([27, 100, 190]);
	});

	it('reads the short form the production build turns #ffffff into', () => {
		expect(parseHex('#fff')).toEqual([255, 255, 255]);
	});

	it('shows a missing colour as mid grey', () => {
		expect(parseHex('')).toEqual([128, 128, 128]);
	});
});

describe('paintColumn', () => {
	// A two-colour table: quietest [1, 2, 3], loudest [4, 5, 6].
	const table = new Uint8ClampedArray(256 * 3);
	table.set([1, 2, 3], 0);
	table.set([4, 5, 6], 255 * 3);

	/** Paint a one-pixel-wide column, and return each pixel's colour, top first. */
	function paint(values: number[], range: Range): number[][] {
		const image = { width: 1, data: new Uint8ClampedArray(values.length * 4) } as ImageData;
		paintColumn(image, 0, values, range, table);
		return values.map((_, row) => [...image.data.slice(row * 4, row * 4 + 3)]);
	}

	it('draws the lowest band at the bottom, louder values darker', () => {
		expect(paint([-80, -20], { low: -80, high: -20 })).toEqual([
			[4, 5, 6],
			[1, 2, 3]
		]);
	});

	it('gives a flat picture, all one value, the quietest colour', () => {
		expect(paint([-120, -120], { low: -120, high: -120 })).toEqual([
			[1, 2, 3],
			[1, 2, 3]
		]);
	});
});
