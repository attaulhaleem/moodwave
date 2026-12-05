import { describe, expect, it } from 'vitest';
import { isDropout } from './dropout.ts';

describe('isDropout', () => {
	it('is true for a block of exact zeros, in every channel', () => {
		expect(isDropout([new Float32Array(128), new Float32Array(128)])).toBe(true);
	});

	it('is false for quiet sound, which is never exactly zero', () => {
		const quiet = new Float32Array(128).fill(1e-6);
		expect(isDropout([quiet])).toBe(false);
	});

	it('is false when any sample in any channel has sound', () => {
		const left = new Float32Array(128);
		const right = new Float32Array(128);
		right[127] = 0.01;
		expect(isDropout([left, right])).toBe(false);
	});
});
