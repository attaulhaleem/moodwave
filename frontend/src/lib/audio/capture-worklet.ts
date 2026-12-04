// Globals of the browser's audio thread, which TypeScript's browser types don't include.
declare class AudioWorkletProcessor {
	readonly port: MessagePort;
}
declare function registerProcessor(name: string, processor: typeof AudioWorkletProcessor): void;

/** Runs on the audio thread: passes every block of microphone samples to the page, unchanged. */
class CaptureProcessor extends AudioWorkletProcessor {
	process(inputs: Float32Array[][]): boolean {
		// One array of 128 samples per microphone channel; none until its sound arrives.
		const channels = inputs[0];
		if (channels.length > 0) {
			// postMessage sends a copy, so the browser can reuse its arrays for the next block.
			this.port.postMessage(channels);
		}
		return true; // keep running until the recording stops
	}
}

registerProcessor('capture', CaptureProcessor);
