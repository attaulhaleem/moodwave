import captureWorkletUrl from './capture-worklet.ts?worker&url';
import { isDropout } from './dropout.ts';
import { mixToMono, Sound } from './sound.ts';
import { encodeWav } from './wav.ts';

/** The longest recording: the backend refuses anything longer. */
export const MAX_SECONDS = 10;

export type Recording = {
	/** The sound so far, mixed to mono, for showing it live. */
	sound: Sound;
	/** Processing the browser kept on although asked not to, e.g. ['noise suppression']. */
	processingLeftOn: string[];
	/** Stop recording, turn the microphone off, and return the sound as a WAV file. */
	stop: () => Promise<Blob>;
};

/**
 * Start recording the microphone as it is: its own channels, with no browser processing, like
 * the training recordings. The backend does the rest, as in training.
 * onProgress gets the seconds recorded so far; nothing past MAX_SECONDS is kept.
 */
export async function startRecording(onProgress: (seconds: number) => void): Promise<Recording> {
	const stream = await openMicrophone();
	const settings = stream.getAudioTracks()[0].getSettings();

	// Run at the browser's own rate. Asking for another one, such as the microphone's, adds a
	// resampling step to the audio thread, which makes it likelier to run short of sound.
	const context = new AudioContext();
	const maxFrames = MAX_SECONDS * context.sampleRate;
	const blocks: Float32Array[][] = []; // each block: one array per channel
	let frameCount = 0;
	const sound = Sound.empty(context.sampleRate, MAX_SECONDS);

	function collect(block: Float32Array[]): void {
		if (frameCount >= maxFrames) return;
		if (isDropout(block)) return; // the browser's filler, not sound: the take stays continuous
		// Cut the last block, so the recording ends at exactly MAX_SECONDS.
		const kept = block.map((samples) => samples.subarray(0, maxFrames - frameCount));
		blocks.push(kept);
		sound.append(mixToMono(kept));
		frameCount += kept[0].length;
		onProgress(frameCount / context.sampleRate);
	}

	async function release(): Promise<void> {
		// Turns the microphone off, and with it the browser's recording indicator.
		for (const track of stream.getTracks()) track.stop();
		await context.close();
	}

	try {
		await context.audioWorklet.addModule(captureWorkletUrl);
		const capture = new AudioWorkletNode(context, 'capture');
		capture.port.onmessage = (event: MessageEvent<Float32Array[]>) => collect(event.data);
		context.createMediaStreamSource(stream).connect(capture);
		// Connected to the speakers so every browser keeps it running; it only sends them silence.
		capture.connect(context.destination);
		// Some browsers start the audio paused when it is set up after asking for permission.
		await context.resume();
	} catch (error) {
		await release();
		throw error;
	}

	return {
		sound,
		processingLeftOn: processingLeftOn(settings),
		stop: async () => {
			await release();
			if (frameCount === 0) throw new Error('No sound arrived from the microphone.');
			return encodeWav(joinBlocks(blocks, frameCount), context.sampleRate);
		}
	};
}

/** Ask for the microphone, with the browser's own processing turned off. */
async function openMicrophone(): Promise<MediaStream> {
	// The training recordings had none of this: it changes the voice in ways the models never heard.
	const audio = { echoCancellation: false, noiseSuppression: false, autoGainControl: false };
	try {
		return await navigator.mediaDevices.getUserMedia({ audio });
	} catch (error) {
		if (error instanceof DOMException && error.name === 'NotAllowedError') {
			const message =
				'Microphone access is blocked. Allow it in the browser, or upload a file.';
			throw new Error(message, { cause: error });
		}
		if (error instanceof DOMException && error.name === 'NotFoundError') {
			throw new Error('No microphone was found. Upload a file instead.', { cause: error });
		}
		throw error;
	}
}

/** The processing the browser reports as still on: a request to turn it off is only a wish. */
function processingLeftOn(settings: MediaTrackSettings): string[] {
	const leftOn: string[] = [];
	if (settings.echoCancellation) leftOn.push('echo cancellation');
	if (settings.noiseSuppression) leftOn.push('noise suppression');
	if (settings.autoGainControl) leftOn.push('automatic gain control');
	return leftOn;
}

/** Join the blocks into one long array per channel. */
function joinBlocks(blocks: Float32Array[][], frameCount: number): Float32Array[] {
	const channels = blocks[0].map(() => new Float32Array(frameCount));
	let offset = 0;
	for (const block of blocks) {
		for (let channel = 0; channel < channels.length; channel++) {
			channels[channel].set(block[channel], offset);
		}
		offset += block[0].length;
	}
	return channels;
}
