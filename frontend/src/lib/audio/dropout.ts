/** The longest run of exact zeros taken for the browser's filler; longer runs are kept. */
export const MAX_DROPOUT_SECONDS = 0.2;

/** Whether every sample is exactly 0: digital silence. */
export function isAllZero(samples: Float32Array): boolean {
	return samples.every((sample) => sample === 0);
}

/**
 * Drops the browser's filler from the microphone's sound.
 *
 * When its audio thread runs short of microphone sound for a moment, the browser fills the gap
 * with exact zeros, which would cut a silent hole into what was said. A working microphone
 * always picks up a little noise, so a short run of exact zeros is filler and is dropped. A
 * longer run is kept: a muted microphone, or one that mutes itself between words, sends it.
 */
export class DropoutFilter {
	readonly #maxZeros: number;
	#zeros = 0; // samples in the current run of zeros
	#held: Float32Array[] = []; // its blocks, held back until the run is long enough to keep

	constructor(sampleRate: number) {
		this.#maxZeros = Math.round(MAX_DROPOUT_SECONDS * sampleRate);
	}

	/** Take the next block of sound; returns the blocks to keep from here on, in order. */
	push(block: Float32Array): Float32Array[] {
		if (!isAllZero(block)) {
			// Any zeros held back were a short run: filler.
			this.#zeros = 0;
			this.#held = [];
			return [block];
		}
		this.#zeros += block.length;
		this.#held.push(block);
		if (this.#zeros <= this.#maxZeros) return []; // too short to tell yet
		// Too long for filler: real silence, kept from the start of the run.
		const kept = this.#held;
		this.#held = [];
		return kept;
	}
}
