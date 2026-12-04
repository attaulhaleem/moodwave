import { predict, type Model, type Prediction } from '#lib/api.ts';
import { MAX_SECONDS, startRecording, type Recording } from '#lib/audio/microphone.ts';
import type { Sound } from '#lib/audio/sound.ts';
import { modelsFor } from '#lib/languages.ts';

/** Where the visitor is: about to record, recording, waiting for the models, or reading results. */
export type Phase = 'ready' | 'starting' | 'recording' | 'analysing' | 'done';

/** One recording, as sent to the server. */
export type Take = {
	file: Blob; // sent to the server as it is
	url: string; // the file's address in the browser, for playing it back
};

/**
 * The visitor's take and the models' answers. Kept for the whole visit, so the results are
 * still there after a look at another page.
 */
class Session {
	phase: Phase = $state('ready');
	/** The language the visitor speaks, or ALL_LANGUAGES; '' until the models are known. */
	language = $state('');
	/** The models to ask, by id. */
	modelIds: string[] = $state([]);
	/** The sound on the tape: growing while recording, then the take's. */
	sound: Sound | null = $state.raw(null);
	take: Take | null = $state.raw(null);
	// Raw: always replaced whole, so Svelte needn't watch each of the spectrogram's numbers.
	predictions: Prediction[] = $state.raw([]);
	/** The models behind `predictions`: differs from modelIds once the visitor changes them. */
	analysedIds: string[] = $state.raw([]);
	/** True once the chosen models differ from those that analysed the take. */
	modelsChanged = $derived(!sameItems(this.modelIds, this.analysedIds));
	/** Why the last action failed, to show the visitor. */
	error = $state('');
	/** Something that may make the results less reliable. */
	warning = $state('');

	#recording: Recording | null = null;

	/** Switch to a language, with all of its models chosen. */
	chooseLanguage(language: string, models: Model[]): void {
		this.language = language;
		this.modelIds = modelsFor(models, language).map((model) => model.id);
	}

	/** Turn the microphone on and start recording. The previous take goes once it starts. */
	async record(): Promise<void> {
		const before = this.phase;
		this.phase = 'starting'; // the browser may be asking for permission
		this.error = '';
		try {
			this.#recording = await startRecording((seconds) => this.#progress(seconds));
		} catch (error) {
			this.error = messageOf(error);
			this.phase = before;
			return;
		}
		this.#forgetTake();
		this.sound = this.#recording.sound;
		this.warning = processingWarning(this.#recording.processingLeftOn);
		this.phase = 'recording';
	}

	/** Stop recording, then send the take to the models. */
	async stop(): Promise<void> {
		const recording = this.#recording;
		if (!recording) return; // already stopped: by the button, or by reaching the limit
		this.#recording = null;
		this.phase = 'analysing';
		let file: Blob;
		try {
			file = await recording.stop();
		} catch (error) {
			this.error = messageOf(error);
			this.phase = 'ready';
			return;
		}
		this.take = { file, url: URL.createObjectURL(file) };
		await this.analyse();
	}

	/** Turn the microphone off and drop the recording, e.g. when the visitor leaves the page. */
	async cancel(): Promise<void> {
		const recording = this.#recording;
		if (!recording) return;
		this.#recording = null;
		this.phase = 'ready';
		await recording.stop().catch(() => undefined); // an empty recording is fine here
	}

	/** Ask the chosen models about the take. */
	async analyse(): Promise<void> {
		if (!this.take) return;
		const modelIds = [...this.modelIds]; // as they are now, even if the visitor changes them
		this.phase = 'analysing';
		this.error = '';
		try {
			this.predictions = await predict(this.take.file, modelIds);
			this.analysedIds = modelIds;
		} catch (error) {
			this.error = messageOf(error);
		}
		this.phase = 'done';
	}

	#progress(seconds: number): void {
		if (seconds >= MAX_SECONDS) void this.stop();
	}

	#forgetTake(): void {
		// Free the old file's address before it is replaced.
		if (this.take) URL.revokeObjectURL(this.take.url);
		this.take = null;
		this.sound = null;
		this.predictions = [];
		this.analysedIds = [];
	}
}

export const session = new Session();

/** The message of an error, whatever was thrown. */
function messageOf(error: unknown): string {
	return error instanceof Error ? error.message : String(error);
}

/** True if both lists hold the same items, in any order. */
function sameItems(a: string[], b: string[]): boolean {
	return a.length === b.length && a.every((item) => b.includes(item));
}

/** A warning about the browser's own processing, if it kept any on. */
function processingWarning(leftOn: string[]): string {
	if (leftOn.length === 0) return '';
	return `This browser kept its ${leftOn.join(', ')} on, which can make the results less reliable.`;
}
