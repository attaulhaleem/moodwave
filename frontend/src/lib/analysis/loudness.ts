import { HOP_SECONDS, WINDOW_SECONDS } from './spectrogram.ts';

/** The quietest level shown, in dB below full scale; anything quieter counts as silence. */
export const SILENCE_DB = -60;

/** Root mean square: the average strength of the samples, from 0 to 1. */
export function rms(samples: Float32Array): number {
	if (samples.length === 0) return 0;
	let sum = 0;
	for (const sample of samples) sum += sample * sample;
	return Math.sqrt(sum / samples.length);
}

/** A strength from 0 to 1 in decibels (0 dB at full scale), never below SILENCE_DB. */
export function decibels(strength: number): number {
	return Math.max(SILENCE_DB, 20 * Math.log10(strength));
}

/** How loud the samples are, from 0 (silence) to 1 (full scale), on a decibel scale. */
export function level(samples: Float32Array): number {
	return 1 - decibels(rms(samples)) / SILENCE_DB;
}

/** The loudness every 10 ms, in dB below the loudest moment (0 dB), never below SILENCE_DB. */
export function loudnessContour(samples: Float32Array, sampleRate: number): number[] {
	const size = Math.round(sampleRate * WINDOW_SECONDS);
	const hop = Math.round(sampleRate * HOP_SECONDS);
	const count = samples.length < size ? 0 : Math.floor((samples.length - size) / hop) + 1;
	const strengths = Array.from({ length: count }, (_, i) =>
		rms(samples.subarray(i * hop, i * hop + size))
	);
	const loudest = Math.max(...strengths);
	return strengths.map((strength) => decibels(loudest > 0 ? strength / loudest : 0));
}
