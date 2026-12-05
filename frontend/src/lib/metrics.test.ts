import { describe, expect, it } from 'vitest';
import { chanceOf, rowShares, whenItSays } from '#lib/metrics.ts';
import { makeModel } from '#lib/testData.ts';

// Rows are the true emotions, columns what the model said, both in label order.
const model = makeModel('cnn', ['en'], {
	labels: ['anger', 'fear', 'neutral'],
	confusion: [
		[6, 2, 0],
		[3, 5, 0],
		[1, 0, 0]
	]
});

describe('chanceOf', () => {
	it('is one in the number of emotions', () => {
		expect(chanceOf(model)).toBeCloseTo(1 / 3);
	});
});

describe('whenItSays', () => {
	it('gives the share of right answers and the usual mistake', () => {
		// It said anger 10 times: 6 were anger, 3 fear, 1 neutral.
		expect(whenItSays(model, 'anger')).toEqual({ right: 0.6, otherwise: 'fear' });
	});

	it('has no usual mistake when the model was always right', () => {
		const perfect = makeModel('cnn', ['en'], {
			labels: ['anger', 'fear'],
			confusion: [
				[2, 0],
				[0, 3]
			]
		});
		expect(whenItSays(perfect, 'fear')).toEqual({ right: 1, otherwise: null });
	});

	it('is null for an emotion the model never said', () => {
		expect(whenItSays(model, 'neutral')).toBeNull();
	});

	it('is null without test results or for an unknown emotion', () => {
		expect(whenItSays(makeModel('cnn', ['en']), 'anger')).toBeNull();
		expect(whenItSays(model, 'happiness')).toBeNull();
	});
});

describe('rowShares', () => {
	it('turns each row into shares that add up to 1, leaving empty rows at 0', () => {
		expect(
			rowShares([
				[3, 1],
				[0, 0]
			])
		).toEqual([
			[0.75, 0.25],
			[0, 0]
		]);
	});
});
