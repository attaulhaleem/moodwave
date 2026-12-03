import { PUBLIC_API_URL } from '$app/env/public';

/** A model, as GET /models describes it: its manifest plus its id. */
export type Model = {
	id: string;
	display_name: string;
	languages: string[];
	corpora: string[];
	arch: string;
	labels: string[];
	uar?: number;
};

/** Every model the server has loaded. */
export async function getModels(): Promise<Model[]> {
	const response = await callApi('/models');
	return (await response.json()) as Model[];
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
		throw new Error(`The server answered ${response.status} ${response.statusText}.`);
	}
	return response;
}
