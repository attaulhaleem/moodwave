import type { Model } from '#lib/api.ts';

/** The language choice that lists every model, whatever its languages. */
export const ALL_LANGUAGES = 'all';

/** The English name of a language code, e.g. 'German' for 'de'. */
export function languageName(code: string): string {
	if (code === ALL_LANGUAGES) return 'All languages';
	try {
		return new Intl.DisplayNames(['en'], { type: 'language' }).of(code) ?? code;
	} catch {
		return code; // not a valid language code, so shown as it is
	}
}

/** Every language some model supports, e.g. ['en', 'de'], sorted by name. */
export function languagesOf(models: Model[]): string[] {
	const codes = new Set(models.flatMap((model) => model.languages));
	return [...codes].sort((a, b) => languageName(a).localeCompare(languageName(b)));
}

/** The models for a language choice. A model trained on several languages counts for each. */
export function modelsFor(models: Model[], language: string): Model[] {
	if (language === ALL_LANGUAGES) return models;
	return models.filter((model) => model.languages.includes(language));
}

/**
 * The language to start with: the first of the browser's languages that a model supports
 * ('de' for 'de-AT' too), or else the first language.
 */
export function preferredLanguage(
	languages: string[],
	browserLanguages: readonly string[]
): string {
	for (const browserLanguage of browserLanguages) {
		const code = browserLanguage.split('-')[0].toLowerCase();
		if (languages.includes(code)) return code;
	}
	return languages[0];
}
