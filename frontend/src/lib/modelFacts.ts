import type { Model } from '#lib/api.ts';
import { count } from '#lib/format.ts';

/** How each kind of training reads in the app. */
export const TRAINING_NAMES: Record<NonNullable<Model['training']>, string> = {
	scratch: 'from scratch',
	transfer: 'transfer learning'
};

/** A model's key facts, e.g. "CNN · from scratch · 8 emotions". */
export function factsOf(model: Model): string {
	const parts = [model.arch];
	if (model.training) parts.push(TRAINING_NAMES[model.training]);
	parts.push(count(model.labels.length, 'emotion'));
	return parts.join(' · ');
}
