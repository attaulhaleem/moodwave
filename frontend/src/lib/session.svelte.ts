import { MAX_UPLOAD_BYTES, predict, type Model, type Prediction } from '#lib/api.ts';
import { decodeAudio } from '#lib/audio/decode.ts';
import { MAX_SECONDS, startRecording, type Recording } from '#lib/audio/microphone.ts';
import type { Sound } from '#lib/audio/sound.ts';
import { modelsFor } from '#lib/languages.ts';

/** Where the visitor is: about to record, recording, waiting for the models, or reading results. */
export type Phase = 'ready' | 'starting' | 'recording' | 'analysing' | 'done';

/** One recording or uploaded file, as sent to the server. */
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
	/** The sound on the tape: growing while recording, then the take's, decoded. */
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
	/** True when the last analysis failed, so the same take can be sent again. */
	analysisFailed = $state(false);
	/** Something that may make the results less reliable. */
	warning = $state('');

	#recording: Recording | null = null;
	// Counts the microphone starts; cancel() moves it on, so a start still under way can tell.
	#starts = 0;

	/** Switch to a language, with all of its models chosen. */
	chooseLanguage(language: string, models: Model[]): void {
		this.language = language;
		this.modelIds = modelsFor(models, language).map((model) => model.id);
	}

	/** Turn the microphone on and start recording. The previous take goes once it starts. */
	async record(): Promise<void> {
		const before = this.phase;
		const start = ++this.#starts;
		this.phase = 'starting'; // the browser may be asking for permission
		this.error = '';
		let recording: Recording;
		try {
			recording = await startRecording((seconds) => this.#progress(seconds));
		} catch (error) {
			if (start !== this.#starts) return; // cancelled meanwhile: nothing to report
			this.error = messageOf(error);
			this.phase = before;
			return;
		}
		if (start !== this.#starts) {
			// Cancelled while the microphone was starting: turn it straight off again.
			void recording.stop().catch(() => undefined);
			return;
		}
		this.#recording = recording;
		this.#forgetTake();
		this.sound = recording.sound;
		this.warning = processingWarning(recording.processingLeftOn);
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
			this.#fail(messageOf(error));
			return;
		}
		await this.#useFile(file);
	}

	/** Use an audio file as the take, and send it to the models. */
	async upload(file: File): Promise<void> {
		if (this.phase !== 'ready' && this.phase !== 'done') return; // busy with another take
		this.error = '';
		this.phase = 'analysing';
		await this.#useFile(file);
	}

	/**
	 * Stop starting or recording, turn the microphone off and drop what was recorded. For when
	 * the visitor cancels, or leaves the page.
	 */
	cancel(): void {
		this.#starts++; // a microphone still starting is turned off as soon as it is on
		const recording = this.#recording;
		this.#recording = null;
		if (recording) {
			// The half-made take goes; the one before it went when recording began.
			this.sound = null;
			this.warning = '';
			void recording.stop().catch(() => undefined); // an empty recording is fine here
		}
		if (this.phase === 'starting' || this.phase === 'recording') {
			this.phase = this.take ? 'done' : 'ready';
		}
	}

	/** Ask the chosen models about the take. */
	async analyse(): Promise<void> {
		if (!this.take) return;
		const modelIds = [...this.modelIds]; // as they are now, even if the visitor changes them
		// The server takes no models to mean all of them, so wait until the visitor picks some.
		if (modelIds.length === 0) {
			this.phase = 'done';
			return;
		}
		this.phase = 'analysing';
		this.error = '';
		this.analysisFailed = false;
		try {
			this.predictions = await predict(this.take.file, modelIds);
			this.analysedIds = modelIds;
		} catch (error) {
			this.error = messageOf(error);
			this.analysisFailed = true;
		}
		this.phase = 'done';
	}

	#progress(seconds: number): void {
		if (seconds >= MAX_SECONDS) void this.stop();
	}

	/** Decode a new take for the tape, then send it to the models. */
	async #useFile(file: Blob): Promise<void> {
		// Checked here, as the server refuses larger files with a less helpful message.
		if (file.size > MAX_UPLOAD_BYTES) {
			const megabytes = (file.size / 1_000_000).toFixed(1);
			const limit = MAX_UPLOAD_BYTES / 1_000_000;
			this.#fail(`The file is ${megabytes} MB; the limit is ${limit} MB.`);
			return;
		}
		let sound: Sound;
		try {
			sound = await decodeAudio(file);
		} catch {
			this.#fail("This file couldn't be read as audio.");
			return;
		}
		// Checked here too, for the same reason.
		if (sound.duration > MAX_SECONDS) {
			this.#fail(
				`The file is ${sound.duration.toFixed(1)} s long; the limit is ${MAX_SECONDS} s.`
			);
			return;
		}
		this.#forgetTake();
		this.take = { file, url: URL.createObjectURL(file) };
		this.sound = sound;
		await this.analyse();
	}

	/** Show why something failed, and go back to the last take, if there is one. */
	#fail(message: string): void {
		this.error = message;
		this.phase = this.take ? 'done' : 'ready';
	}

	#forgetTake(): void {
		// Free the old file's address before it is replaced.
		if (this.take) URL.revokeObjectURL(this.take.url);
		this.take = null;
		this.sound = null;
		this.predictions = [];
		this.analysedIds = [];
		this.analysisFailed = false;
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
