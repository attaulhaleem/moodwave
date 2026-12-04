import { describe, expect, it } from 'vitest';
import type { Model } from '#lib/api.ts';
import {
	ALL_LANGUAGES,
	languageName,
	languagesOf,
	modelsFor,
	preferredLanguage
} from '#lib/languages.ts';

/** A model with only the fields these tests need. */
function model(id: string, languages: string[]): Model {
	return {
		id,
		languages,
		display_name: id,
		corpora: [],
		arch: 'CNN',
		labels: ['anger'],
		features: { duration_s: 3 }
	};
}

const english = model('en-cnn', ['en']);
const german = model('de-cnn', ['de']);
const both = model('de-en-cnn', ['de', 'en']);

describe('languageName', () => {
	it('names a language code in English', () => {
		expect(languageName('de')).toBe('German');
	});

	it('names the choice of all languages', () => {
		expect(languageName(ALL_LANGUAGES)).toBe('All languages');
	});
});

describe('languagesOf', () => {
	it('lists each language once, sorted by name', () => {
		expect(languagesOf([english, both, german])).toEqual(['en', 'de']);
	});
});

describe('modelsFor', () => {
	it('lists a model trained on several languages under each of them', () => {
		expect(modelsFor([english, german, both], 'de')).toEqual([german, both]);
	});

	it('lists every model for all languages', () => {
		expect(modelsFor([english, german], ALL_LANGUAGES)).toEqual([english, german]);
	});
});

describe('preferredLanguage', () => {
	it("picks the first of the browser's languages that a model supports", () => {
		expect(preferredLanguage(['en', 'de'], ['fr-FR', 'de-AT', 'en-GB'])).toBe('de');
	});

	it('falls back to the first language', () => {
		expect(preferredLanguage(['en', 'de'], ['fr-FR'])).toBe('en');
	});
});
