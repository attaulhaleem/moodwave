import { describe, expect, it } from 'vitest';
import {
	ALL_LANGUAGES,
	languageName,
	languagesOf,
	modelsFor,
	preferredLanguage
} from '#lib/languages.ts';
import { makeModel } from '#lib/testData.ts';

const english = makeModel('en-cnn', ['en']);
const german = makeModel('de-cnn', ['de']);
const both = makeModel('de-en-cnn', ['de', 'en']);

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
