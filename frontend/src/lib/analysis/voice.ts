// A few numbers that sum up how a take sounds: the cues emotions change.

/** Speech is anything within this many dB of the loudest moment. */
const SPEECH_DB = -30;

export type VoiceSummary = {
	speakingSeconds: number;
	medianPitch: number | null; // Hz; null if no voice was found
	// The middle 80 % of the pitch (10th to 90th percentile), and its width in semitones.
	pitchRange: { low: number; high: number; semitones: number } | null;
};

/** Sum up pitch and loudness contours, both with a value every `step` seconds. */
export function summarise(
	pitch: (number | null)[],
	loudness: number[],
	step: number
): VoiceSummary {
	const voiced = pitch.filter((hz) => hz !== null).sort((a, b) => a - b);
	const speaking = loudness.filter((db) => db >= SPEECH_DB).length;
	if (voiced.length === 0) {
		return { speakingSeconds: speaking * step, medianPitch: null, pitchRange: null };
	}
	const low = percentile(voiced, 0.1);
	const high = percentile(voiced, 0.9);
	return {
		speakingSeconds: speaking * step,
		medianPitch: percentile(voiced, 0.5),
		// 12 semitones make an octave: a doubling of the pitch.
		pitchRange: { low, high, semitones: 12 * Math.log2(high / low) }
	};
}

/** The value a share `p` of the way through sorted values, e.g. 0.5 for the median. */
function percentile(sorted: number[], p: number): number {
	return sorted[Math.min(sorted.length - 1, Math.floor(p * sorted.length))];
}
