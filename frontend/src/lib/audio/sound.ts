/**
 * Mono audio. While recording it fills up as the microphone's samples arrive: only the
 * first `length` samples hold sound so far. Not reactive: readers check it on each frame.
 */
export class Sound {
	readonly sampleRate: number;
	readonly samples: Float32Array;
	length: number;

	constructor(sampleRate: number, samples: Float32Array, length = samples.length) {
		this.sampleRate = sampleRate;
		this.samples = samples;
		this.length = length;
	}

	/** Room for `seconds` of sound, to fill while recording. */
	static empty(sampleRate: number, seconds: number): Sound {
		return new Sound(sampleRate, new Float32Array(Math.round(sampleRate * seconds)), 0);
	}

	/** Seconds of sound so far. */
	get duration(): number {
		return this.length / this.sampleRate;
	}

	/** Add samples at the end. Anything past the room left is dropped. */
	append(block: Float32Array): void {
		const kept = block.subarray(0, this.samples.length - this.length);
		this.samples.set(kept, this.length);
		this.length += kept.length;
	}

	/** The last `seconds` of sound so far. */
	recent(seconds: number): Float32Array {
		const start = Math.max(0, this.length - Math.round(seconds * this.sampleRate));
		return this.samples.subarray(start, this.length);
	}
}

/** Mix several channels into one by averaging them, like the backend does. */
export function mixToMono(channels: Float32Array[]): Float32Array {
	if (channels.length === 1) return channels[0];
	const mono = new Float32Array(channels[0].length);
	for (const channel of channels) {
		for (let i = 0; i < mono.length; i++) mono[i] += channel[i] / channels.length;
	}
	return mono;
}
