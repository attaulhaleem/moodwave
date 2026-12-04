import { describe, expect, it } from 'vitest';
import { rampStep } from '#lib/charts/colormap.ts';

describe('rampStep', () => {
	it('picks the nearest of the six colours', () => {
		expect([0, 0.09, 0.11, 0.5, 0.95, 1].map(rampStep)).toEqual([0, 0, 1, 3, 5, 5]);
	});

	it('keeps levels outside 0 to 1 at the ends', () => {
		expect([-0.5, 1.5].map(rampStep)).toEqual([0, 5]);
	});
});
