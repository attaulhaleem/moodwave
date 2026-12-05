import type { Features, Model, Prediction, Window } from '#lib/api.ts';

/** Models that turn sound into the same picture, with one of their spectrograms. */
export type InputGroup = { prediction: Prediction; features: Features; names: string[] };

/**
 * Group the predictions whose models make the same spectrogram from a take. Their settings
 * may differ only in mean and std, which rescale the numbers but not the picture.
 */
export function inputGroups(predictions: Prediction[], models: Model[]): InputGroup[] {
	const groups = new Map<string, InputGroup>();
	for (const prediction of predictions) {
		const model = models.find((candidate) => candidate.id === prediction.id);
		if (!model) continue; // the server's models changed since the page loaded
		const settings = Object.entries(model.features).filter(
			([name]) => name !== 'mean' && name !== 'std'
		);
		const key = JSON.stringify(settings);
		const group = groups.get(key);
		if (group) group.names.push(model.display_name);
		else groups.set(key, { prediction, features: model.features, names: [model.display_name] });
	}
	return [...groups.values()];
}

/**
 * The stretches of the take the models heard, each once. Usually one: models with the same
 * settings cut a take in the same place.
 */
export function heardWindows(predictions: Prediction[]): Window[] {
	const windows = new Map<string, Window>();
	for (const { window_s: window } of predictions) {
		if (!window) continue;
		// Windows that round to the same 10 ms count as the same; the first is kept.
		const key = window.map((seconds) => seconds.toFixed(2)).join('-');
		if (!windows.has(key)) windows.set(key, window);
	}
	return [...windows.values()];
}
