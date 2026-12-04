import { describe, expect, it } from 'vitest';
import { loudnessContour } from '#lib/analysis/loudness.ts';
import { pitchContour } from '#lib/analysis/pitch.ts';
import { summarise } from '#lib/analysis/voice.ts';

const RATE = 16_000;

/** A voice-like sound: `hz` and its harmonics, for `seconds`. */
function voice(hz: number, seconds: number, amplitude = 0.3): Float32Array {
	return Float32Array.from({ length: Math.round(RATE * seconds) }, (_, i) => {
		let sample = 0;
		for (let k = 1; k <= 8; k++) sample += Math.sin((2 * Math.PI * k * hz * i) / RATE) / k;
		return amplitude * sample;
	});
}

/** Sounds one after the other. */
function join(...parts: Float32Array[]): Float32Array {
	const joined = new Float32Array(parts.reduce((total, part) => total + part.length, 0));
	let offset = 0;
	for (const part of parts) {
		joined.set(part, offset);
		offset += part.length;
	}
	return joined;
}

describe('pitchContour', () => {
	it('finds the pitch of a voice, not half or double it', () => {
		for (const hz of [90, 150, 220, 380]) {
			const pitch = pitchContour(voice(hz, 0.5), RATE).filter((value) => value !== null);
			expect(pitch.length).toBeGreaterThan(30);
			for (const value of pitch) expect(value).toBeCloseTo(hz, -1);
		}
	});

	it("doesn't jump to a high pitch where the voice stops", () => {
		// A syllable that fades out fast, then silence.
		const syllable = voice(150, 0.3).map(
			(sample, i, all) => sample * Math.sqrt(1 - i / all.length)
		);
		const pitch = pitchContour(join(syllable, new Float32Array(RATE / 4)), RATE);
		for (const value of pitch) if (value !== null) expect(value).toBeLessThan(200);
	});

	it('finds no pitch in silence', () => {
		const pitch = pitchContour(join(voice(150, 0.3), new Float32Array(RATE / 2)), RATE);
		expect(pitch.slice(-20).every((value) => value === null)).toBe(true);
	});
});

describe('loudnessContour', () => {
	it('puts the loudest moment at 0 dB and a part ten times quieter at -20 dB', () => {
		const loudness = loudnessContour(join(voice(150, 0.3), voice(150, 0.3, 0.03)), RATE);
		expect(Math.max(...loudness)).toBeCloseTo(0);
		expect(loudness.at(-1)).toBeCloseTo(-20, 0);
	});
});

describe('summarise', () => {
	it('gives the median pitch, its range in semitones and the time spent speaking', () => {
		const pitch = [null, 100, 100, 200, 200, 200, null];
		const loudness = [-50, -10, -5, 0, -3, -8, -40];
		const summary = summarise(pitch, loudness, 0.01);
		expect(summary.medianPitch).toBe(200);
		expect(summary.pitchRange).toEqual({ low: 100, high: 200, semitones: 12 });
		expect(summary.speakingSeconds).toBeCloseTo(0.05);
	});

	it('has no pitch when nothing was voiced', () => {
		expect(summarise([null, null], [-50, -50], 0.01).medianPitch).toBeNull();
	});
});
