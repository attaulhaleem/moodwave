import { fft, nextPowerOfTwo } from './fft.ts';
import { melPoints } from './mel.ts';

// The spectrograms the browser draws, set up like the models' own.
export const HOP_SECONDS = 0.01; // a column every 10 ms
export const WINDOW_SECONDS = 0.025; // each column looks at 25 ms of sound
export const MAX_HZ = 8000; // the models hear up to 8 kHz: half their 16 kHz sample rate
export const BANDS = 64; // mel bands, low to high
export const FLOOR_DB = -120; // the strength of silence, so it isn't -Infinity

/** Makes spectrogram columns for one sample rate. Its window and bands are worked out once. */
export class SpectrogramMaker {
	readonly sampleRate: number;
	readonly hop: number; // samples from one column to the next
	readonly size: number; // samples in each column's window
	#window: Float64Array;
	#fftSize: number;
	#bins: { first: number; last: number }[]; // the FFT bins in each band
	#fullScale: number; // the power a full-scale sine gives, so it shows as 0 dB

	constructor(sampleRate: number) {
		this.sampleRate = sampleRate;
		this.hop = Math.round(sampleRate * HOP_SECONDS);
		this.size = Math.round(sampleRate * WINDOW_SECONDS);
		this.#fftSize = nextPowerOfTwo(this.size);

		// The Hann window fades each slice in and out, so its edges don't add false frequencies.
		this.#window = Float64Array.from(
			{ length: this.size },
			(_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (this.size - 1))
		);
		const windowSum = this.#window.reduce((sum, value) => sum + value, 0);
		this.#fullScale = (windowSum / 2) ** 2;

		const binHz = sampleRate / this.#fftSize;
		const points = melPoints(BANDS, Math.min(MAX_HZ, sampleRate / 2));
		this.#bins = Array.from({ length: BANDS }, (_, band) => {
			const first = Math.ceil(points[band] / binHz);
			const last = Math.floor(points[band + 2] / binHz);
			// A narrow low band may fall between two bins: it takes the bin nearest its centre.
			if (last < first) {
				const nearest = Math.round(points[band + 1] / binHz);
				return { first: nearest, last: nearest };
			}
			return { first, last };
		});
	}

	/** How many whole columns `length` samples make. */
	columnCount(length: number): number {
		return length < this.size ? 0 : Math.floor((length - this.size) / this.hop) + 1;
	}

	/** Column `index`: the strength of each band in dB (0 dB at full scale), lowest band first. */
	column(samples: Float32Array, index: number): Float32Array {
		const real = new Float64Array(this.#fftSize);
		const imag = new Float64Array(this.#fftSize);
		const start = index * this.hop;
		for (let i = 0; i < this.size; i++) real[i] = samples[start + i] * this.#window[i];
		fft(real, imag);

		const strengths = new Float32Array(BANDS);
		this.#bins.forEach(({ first, last }, band) => {
			let power = 0;
			for (let bin = first; bin <= last; bin++) power += real[bin] ** 2 + imag[bin] ** 2;
			power /= last - first + 1;
			strengths[band] = Math.max(FLOOR_DB, 10 * Math.log10(power / this.#fullScale));
		});
		return strengths;
	}
}
