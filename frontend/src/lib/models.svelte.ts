import { getModels, type Model } from '#lib/api.ts';

type Server = {
	status: 'loading' | 'ready' | 'failed';
	models: Model[];
	error: string; // why the models couldn't be loaded, to show the visitor
};

/** The server's models: loaded once per visit, and shared by every page. */
export const server: Server = $state({ status: 'loading', models: [], error: '' });

/** Ask the server for its models. A sleeping server first wakes up, which can take a minute. */
export async function loadModels(): Promise<void> {
	server.status = 'loading';
	try {
		server.models = await getModels();
		server.status = 'ready';
	} catch (error) {
		server.error = error instanceof Error ? error.message : String(error);
		server.status = 'failed';
	}
}
