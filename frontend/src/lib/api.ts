import { PUBLIC_API_URL } from '$app/env/public';

/** The largest file the server accepts, in bytes. */
export const MAX_UPLOAD_BYTES = 5_000_000;

/** A model, as GET /models describes it: its manifest plus its id. */
export type Model = {
	id: string;
	display_name: string;
	languages: string[];
	corpora: string[];
	arch: string;
	labels: string[];
	features: Features;
	// Optional test results, all on speakers the model never heard:
	training?: 'scratch' | 'transfer'; // trained from scratch, or from a pretrained network
	uar?: number; // unweighted average recall, from 0 to 1
	accuracy?: number;
	macro_f1?: number;
	confusion?: number[][]; // counts: rows are true labels, columns predicted, in label order
	evaluation?: string; // how it was tested, in a sentence
	test_speakers?: number;
};

/** How a model turns sound into its input spectrogram. The server sends a few more settings. */
export type Features = {
	sample_rate: number; // Hz
	duration_s: number; // seconds of sound the model hears
	hop_length: number; // samples from one spectrogram column to the next
	n_mels: number; // mel bands: the spectrogram's height
	mean: number; // the training data's log-mel mean and standard deviation, which the
	std: number; // spectrogram was standardised with
};

/** One model's answer, as POST /predict gives it. */
export type Prediction = {
	id: string;
	labels: string[];
	probabilities: number[]; // one per label, in the same order
	top_label: string;
	spectrogram: number[][]; // what the model saw: one row per mel band, lowest first
	window_s?: Window; // where in the take that spectrogram comes from; older servers leave it out
};
/** A stretch of a take: its start and end, in seconds. */
export type Window = [start: number, end: number];

/** Every model the server has loaded. */
export async function getModels(): Promise<Model[]> {
	const response = await callApi('/models');
	return (await response.json()) as Model[];
}

/** The chosen models' predictions for a recording. */
export async function predict(wav: Blob, modelIds: string[]): Promise<Prediction[]> {
	const form = new FormData();
	form.append('audio', wav, 'recording.wav');
	// The server reads a field sent several times as a list.
	for (const id of modelIds) form.append('model_ids', id);
	const response = await callApi('/predict', { method: 'POST', body: form });
	return (await response.json()) as Prediction[];
}

/** Send a request to the API. Throws an error with a message to show if it fails. */
async function callApi(path: string, options?: RequestInit): Promise<Response> {
	let response: Response;
	try {
		response = await fetch(`${PUBLIC_API_URL}${path}`, options);
	} catch {
		// fetch only throws when no answer arrives: the server is down or the address is wrong.
		throw new Error(`Can't reach the server at ${PUBLIC_API_URL}.`);
	}

	if (!response.ok) {
		throw new Error(await errorMessage(response));
	}
	return response;
}

/** The server's own explanation of an error, e.g. "Could not read the audio file.", if it gave one. */
async function errorMessage(response: Response): Promise<string> {
	try {
		const body = (await response.json()) as { detail?: unknown };
		if (typeof body.detail === 'string') return body.detail;
	} catch {
		// Not JSON, e.g. the plain "Content Too Large" for an upload over the size limit.
	}
	return `The server answered ${response.status} ${response.statusText}.`;
}
