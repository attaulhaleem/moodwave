// Small models and predictions for unit tests.
import type { Features, Model, Prediction, Window } from '#lib/api.ts';

/** The models' default feature settings. */
export const FEATURES: Features = {
	sample_rate: 16_000,
	duration_s: 3,
	hop_length: 160,
	n_mels: 64,
	mean: -50,
	std: 25
};

/** A model with the given id and languages, and anything else to change. */
export function makeModel(id: string, languages: string[], extra: Partial<Model> = {}): Model {
	return {
		id,
		languages,
		display_name: id,
		corpora: [],
		arch: 'CNN',
		labels: ['anger'],
		features: FEATURES,
		...extra
	};
}

/** A prediction from probabilities by label, e.g. { anger: 0.7, fear: 0.3 }, heard from 0 to 3 s. */
export function makePrediction(
	id: string,
	probabilities: Record<string, number>,
	window: Window = [0, 3]
): Prediction {
	const labels = Object.keys(probabilities);
	const values = Object.values(probabilities);
	return {
		id,
		labels,
		probabilities: values,
		top_label: labels[values.indexOf(Math.max(...values))],
		spectrogram: [],
		window_s: window
	};
}
