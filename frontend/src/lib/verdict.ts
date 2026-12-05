import type { Prediction } from '#lib/api.ts';

/** One answer from several models: the emotion most of them put first. */
export type Verdict = {
	label: string;
	votes: number; // the models that put it first
	total: number; // the models that answered
	probability: number; // its average probability across the models
	others: { label: string; votes: number }[]; // the other first choices, most votes first
};

/** One emotion's average probability, split into each model's part of it. */
export type EmotionRow = {
	label: string;
	probability: number; // the average over the models
	parts: Part[]; // one per model that knows the emotion, in the models' order
};
/** One model's part of an emotion's average. */
export type Part = {
	id: string; // the model's id
	probability: number; // what the model itself gave the emotion
	share: number; // its part of the average: its probability over the number of models
};

/** Each emotion any model knows, most likely first, with each model's part of its average. */
export function emotionRows(predictions: Prediction[]): EmotionRow[] {
	const labels = [...new Set(predictions.flatMap((prediction) => prediction.labels))];
	return labels
		.map((label) => ({
			label,
			probability: average(predictions, label),
			parts: predictions.flatMap((prediction) => {
				const i = prediction.labels.indexOf(label);
				if (i === -1) return [];
				const probability = prediction.probabilities[i];
				return [
					{ id: prediction.id, probability, share: probability / predictions.length }
				];
			})
		}))
		.sort((a, b) => b.probability - a.probability);
}

/**
 * The emotion most models put first. A tie goes to the emotion with the higher average
 * probability. Needs at least one prediction.
 */
export function verdictOf(predictions: Prediction[]): Verdict {
	const votes = new Map<string, number>();
	for (const prediction of predictions) {
		votes.set(prediction.top_label, (votes.get(prediction.top_label) ?? 0) + 1);
	}
	const ranked = [...votes.entries()]
		.map(([label, count]) => ({
			label,
			votes: count,
			probability: average(predictions, label)
		}))
		.sort((a, b) => b.votes - a.votes || b.probability - a.probability);

	const [winner, ...others] = ranked;
	return {
		label: winner.label,
		votes: winner.votes,
		total: predictions.length,
		probability: winner.probability,
		others: others.map(({ label, votes }) => ({ label, votes }))
	};
}

/** The probability of `label`, averaged over the models; a model without it counts as 0. */
function average(predictions: Prediction[], label: string): number {
	const sum = predictions.reduce((total, prediction) => {
		const i = prediction.labels.indexOf(label);
		return total + (i === -1 ? 0 : prediction.probabilities[i]);
	}, 0);
	return sum / predictions.length;
}
