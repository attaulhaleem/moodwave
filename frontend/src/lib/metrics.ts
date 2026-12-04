// What a model's test results say about it. Every result comes from speakers it never heard.
import type { Model } from '#lib/api.ts';

/** The share a model gets right by guessing: one in the number of emotions it knows. */
export function chanceOf(model: Model): number {
	return 1 / model.labels.length;
}

/** How a model did on the test set whenever it said one emotion. */
export type Reliability = {
	right: number; // the share of those times it was right, from 0 to 1
	otherwise: string | null; // the true emotion it most often was instead, if it was ever wrong
};

/** How the model did when it said `label`, or null if its test results don't say. */
export function whenItSays(model: Model, label: string): Reliability | null {
	const said = model.labels.indexOf(label);
	if (!model.confusion || said === -1) return null;
	// One count per true emotion, of the times the model said `label`.
	const counts = model.confusion.map((row) => row[said]);
	const total = sum(counts);
	if (total === 0) return null;

	let otherwise: number | null = null;
	counts.forEach((n, truth) => {
		if (truth !== said && n > 0 && (otherwise === null || n > counts[otherwise]))
			otherwise = truth;
	});
	return {
		right: counts[said] / total,
		otherwise: otherwise === null ? null : model.labels[otherwise]
	};
}

/** Each row of a confusion matrix as shares of its total, so every row adds up to 1. */
export function rowShares(confusion: number[][]): number[][] {
	return confusion.map((row) => {
		const total = sum(row);
		return row.map((n) => (total === 0 ? 0 : n / total));
	});
}

function sum(values: number[]): number {
	return values.reduce((total, value) => total + value, 0);
}
