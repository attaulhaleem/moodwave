import { describe, expect, it } from 'vitest';
import { suggestionsFor } from '#lib/sentences.ts';

describe('suggestionsFor', () => {
	it('keeps to the emotions the models know', () => {
		const suggestions = suggestionsFor('en', ['anger', 'sadness']);
		expect(suggestions.map((suggestion) => suggestion.emotion)).toEqual(['anger', 'sadness']);
	});

	it('suggests English sentences for a language it has none for', () => {
		expect(suggestionsFor('zh', ['anger'])).toEqual(suggestionsFor('en', ['anger']));
	});

	it('suggests every sentence when the models know none of their emotions', () => {
		expect(suggestionsFor('de', ['contempt'])).toHaveLength(9);
	});
});
