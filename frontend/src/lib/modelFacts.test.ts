import { describe, expect, it } from 'vitest';
import { factsOf } from '#lib/modelFacts.ts';
import { makeModel } from '#lib/testData.ts';

describe('factsOf', () => {
	it('gives the architecture, training and number of emotions', () => {
		const model = makeModel('cnn', ['en'], { training: 'transfer', labels: ['anger', 'fear'] });
		expect(factsOf(model)).toBe('CNN · transfer learning · 2 emotions');
	});

	it('leaves out the training when the manifest has none', () => {
		expect(factsOf(makeModel('cnn', ['en']))).toBe('CNN · 1 emotion');
	});
});
