// The pitch of a voice over time, found by autocorrelation: a voiced sound repeats once per
// vocal-fold cycle, so each slice matches a copy of itself shifted by one cycle.

import { HOP_SECONDS } from './spectrogram.ts';

const WINDOW_SECONDS = 0.04; // long enough for two cycles at the lowest pitch
const MIN_HZ = 60; // the range of a speaking voice
const MAX_HZ = 500;
const VOICED_MATCH = 0.6; // how well a slice must match its shifted copy (0 to 1) to be voiced
const QUIET_DB = 35; // slices this far below the loudest are silence, whatever they match

/** The pitch in Hz every 10 ms, or null where there is no voice: silence, or noise like "s". */
export function pitchContour(samples: Float32Array, sampleRate: number): (number | null)[] {
	const size = Math.round(sampleRate * WINDOW_SECONDS);
	const hop = Math.round(sampleRate * HOP_SECONDS);
	const shortest = Math.floor(sampleRate / MAX_HZ); // the shifts to try, in samples
	const longest = Math.ceil(sampleRate / MIN_HZ);
	const room = samples.length - size - longest; // each slice needs `longest` samples after it
	const count = room < 0 ? 0 : Math.floor(room / hop) + 1;

	const energies = Array.from({ length: count }, (_, i) => energy(samples, i * hop, size));
	const quietest = Math.max(0, ...energies) * 10 ** (-QUIET_DB / 10);

	return energies.map((ownEnergy, i) => {
		if (ownEnergy === 0 || ownEnergy < quietest) return null;
		const start = i * hop;

		// How well the slice matches each shifted copy, from -1 to 1.
		const matches: number[] = [];
		let shiftedEnergy = energy(samples, start + shortest, size);
		for (let lag = shortest; lag <= longest; lag++) {
			if (lag > shortest) {
				// Slide the shifted window on by one sample.
				shiftedEnergy +=
					samples[start + lag + size - 1] ** 2 - samples[start + lag - 1] ** 2;
			}
			let product = 0;
			for (let j = start; j < start + size; j++) product += samples[j] * samples[j + lag];
			matches.push(product / Math.sqrt(ownEnergy * shiftedEnergy || 1));
		}

		// Only true peaks count: a match that is best at the edge of the range isn't a cycle.
		const peaks = matches
			.map((_, i) => i)
			.filter((i) => i > 0 && i < matches.length - 1)
			.filter((i) => matches[i] >= matches[i - 1] && matches[i] >= matches[i + 1]);
		const best = Math.max(...peaks.map((i) => matches[i]));
		if (peaks.length === 0 || best < VOICED_MATCH) return null;
		// The first peak nearly as good as the best: a later one may be two cycles, half the pitch.
		const peak = peaks.find((i) => matches[i] >= 0.9 * best) ?? peaks[0];
		return sampleRate / (shortest + peak + peakOffset(matches, peak));
	});
}

/** The sum of the squares of `size` samples from `start`. */
function energy(samples: Float32Array, start: number, size: number): number {
	let sum = 0;
	for (let i = start; i < start + size; i++) sum += samples[i] ** 2;
	return sum;
}

/** How far the true peak lies from index i, from a parabola through it and its neighbours. */
function peakOffset(values: number[], i: number): number {
	if (i <= 0 || i >= values.length - 1) return 0;
	const [left, centre, right] = [values[i - 1], values[i], values[i + 1]];
	const curve = left - 2 * centre + right;
	return curve === 0 ? 0 : (0.5 * (left - right)) / curve;
}
