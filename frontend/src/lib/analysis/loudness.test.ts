import { describe, expect, it } from 'vitest';
import { decibels, level, rms, SILENCE_DB } from '#lib/analysis/loudness.ts';

describe('rms', () => {
	it('is the amplitude over √2 for a sine wave', () => {
		const sine = Float32Array.from({ length: 1000 }, (_, i) => 0.5 * Math.sin(i / 10));
		expect(rms(sine)).toBeCloseTo(0.5 / Math.SQRT2, 2);
	});

	it('is 0 for no samples', () => {
		expect(rms(new Float32Array(0))).toBe(0);
	});
});

describe('decibels', () => {
	it('is 0 dB at full scale and -20 dB at a tenth of it', () => {
		expect(decibels(1)).toBe(0);
		expect(decibels(0.1)).toBeCloseTo(-20);
	});

	it('stops at the silence floor', () => {
		expect(decibels(0)).toBe(SILENCE_DB);
	});
});

describe('level', () => {
	it('runs from 0 for silence to 1 at full scale', () => {
		expect(level(new Float32Array(10))).toBe(0);
		expect(level(new Float32Array(10).fill(1))).toBe(1);
	});
});
