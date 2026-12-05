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

/** A marker shape. With the colour, it tells models apart in charts. */
export type Shape = 'circle' | 'square' | 'diamond' | 'triangle';

/** How a model is drawn in every chart. */
export type ModelStyle = { colour: string; shape: Shape };

const COLOURS = 8; // --series-1 to --series-8 in app.css
const SHAPES: Shape[] = ['circle', 'square', 'diamond', 'triangle'];

/**
 * A model's colour and marker, from its place in the server's list, so it looks the same in
 * every chart whichever models are shown.
 */
export function styleOf(modelId: string): ModelStyle {
	const index = Math.max(
		0,
		server.models.findIndex((model) => model.id === modelId)
	);
	return {
		colour: `var(--series-${(index % COLOURS) + 1})`,
		shape: SHAPES[index % SHAPES.length]
	};
}
