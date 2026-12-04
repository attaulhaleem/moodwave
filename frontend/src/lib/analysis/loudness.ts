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
