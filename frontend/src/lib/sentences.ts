/** A sentence to suggest, and the emotion it is written for. */
export type Suggestion = { emotion: string; text: string };

/**
 * One sentence per emotion in each language, short enough to say in about 3 s. Each one
 * invites its emotion, so there is something to hear. The first one shown is the first listed.
 */
const SENTENCES: Record<string, Record<string, string>> = {
	en: {
		happiness: "We got the tickets, we're going!",
		anger: 'I told you not to touch my things!',
		sadness: 'I really thought they would come back.',
		surprise: "Wait, you're here? I had no idea!",
		fear: "Did you hear that? Someone's outside.",
		disgust: "Ugh, something's rotting in the fridge.",
		calm: "Take your time, there's no rush at all.",
		boredom: 'Another hour of this, and then another.',
		neutral: 'The meeting is moved to Thursday at ten.'
	},
	de: {
		happiness: 'Wir haben die Karten, wir fahren hin!',
		anger: 'Ich hab dir gesagt, du sollst das lassen!',
		sadness: 'Ich hatte so gehofft, dass sie zurückkommt.',
		surprise: 'Was, du bist hier? Das wusste ich nicht!',
		fear: 'Hast du das gehört? Da draußen ist jemand.',
		disgust: 'Igitt, im Kühlschrank schimmelt etwas.',
		calm: 'Lass dir Zeit, wir haben keine Eile.',
		boredom: 'Noch eine Stunde, und dann noch eine.',
		neutral: 'Das Treffen ist am Donnerstag um zehn.'
	},
	es: {
		happiness: '¡Tenemos las entradas, nos vamos!',
		anger: '¡Te dije que no tocaras mis cosas!',
		sadness: 'De verdad creí que iba a volver.',
		surprise: '¿Tú aquí? ¡No tenía ni idea!',
		fear: '¿Oíste eso? Hay alguien afuera.',
		disgust: '¡Puaj! Algo se pudrió en la nevera.',
		calm: 'Tómate tu tiempo, no hay prisa.',
		boredom: 'Otra hora más de esto, y luego otra.',
		neutral: 'La reunión es el jueves a las diez.'
	},
	pt: {
		happiness: 'Conseguimos os ingressos, nós vamos!',
		anger: 'Eu falei para não mexer nas minhas coisas!',
		sadness: 'Eu achei mesmo que ela ia voltar.',
		surprise: 'Você aqui? Eu não fazia ideia!',
		fear: 'Você ouviu isso? Tem alguém lá fora.',
		disgust: 'Eca, tem algo podre na geladeira.',
		calm: 'Fique tranquilo, não tem pressa.',
		boredom: 'Mais uma hora disso, e depois outra.',
		neutral: 'A reunião é na quinta às dez.'
	}
};

/**
 * The suggestions for a language, or the English ones if it has none. They keep to the
 * emotions the chosen models know, unless the models know none of them.
 */
export function suggestionsFor(language: string, emotions: string[]): Suggestion[] {
	const all = Object.entries(SENTENCES[language] ?? SENTENCES.en).map(([emotion, text]) => ({
		emotion,
		text
	}));
	const known = all.filter((suggestion) => emotions.includes(suggestion.emotion));
	return known.length > 0 ? known : all;
}
