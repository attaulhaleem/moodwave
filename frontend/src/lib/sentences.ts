/**
 * Sentences to suggest, by language code: short, and fine to say in any emotion. Several are
 * from the corpora the models learned from (RAVDESS, CREMA-D, EmoDB).
 */
const SENTENCES: Record<string, string[]> = {
	en: [
		'Kids are talking by the door.',
		'Dogs are sitting by the door.',
		"It's eleven o'clock.",
		'That is exactly what happened.',
		"I'm on my way to the meeting.",
		'The airplane is almost full.',
		'Maybe tomorrow it will be cold.',
		"I think I've seen this before."
	],
	de: [
		'Der Lappen liegt auf dem Eisschrank.',
		'Das will sie am Mittwoch abgeben.',
		'Heute Abend könnte ich es ihm sagen.',
		'In sieben Stunden wird es so weit sein.',
		'Die wird auf dem Platz sein, wo wir sie immer hinlegen.'
	],
	es: [
		'El tren sale a las nueve.',
		'Mañana vamos a la playa.',
		'La reunión es a las cinco.',
		'Ya está todo listo.',
		'Me lo dijeron ayer.'
	],
	pt: [
		'O trem sai às nove.',
		'Amanhã vamos à praia.',
		'A reunião é às cinco.',
		'Já está tudo pronto.',
		'Eles me contaram ontem.'
	]
};

/** The suggested sentences for a language, or the English ones if it has none. */
export function sentencesFor(language: string): string[] {
	return SENTENCES[language] ?? SENTENCES.en;
}
