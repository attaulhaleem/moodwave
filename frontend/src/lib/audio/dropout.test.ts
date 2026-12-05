import { describe, expect, it } from 'vitest';
import { DropoutFilter, isAllZero, MAX_DROPOUT_SECONDS } from './dropout.ts';

const BLOCK = 128; // samples in a block from the browser's audio thread
// A sample rate at which MAX_DROPOUT_SECONDS is exactly two blocks.
const RATE = (2 * BLOCK) / MAX_DROPOUT_SECONDS;

const zeros = () => new Float32Array(BLOCK);
const sound = () => new Float32Array(BLOCK).fill(0.01);

/** Push each block in turn, and return every block kept. */
function filter(blocks: Float32Array[]): Float32Array[] {
	const dropouts = new DropoutFilter(RATE);
	return blocks.flatMap((block) => dropouts.push(block));
}

describe('isAllZero', () => {
	it('is true for exact zeros only, not for quiet sound', () => {
		expect(isAllZero(zeros())).toBe(true);
		expect(isAllZero(new Float32Array(BLOCK).fill(1e-6))).toBe(false);
	});
});

describe('DropoutFilter', () => {
	it('keeps sound as it comes', () => {
		const [a, b] = [sound(), sound()];
		expect(filter([a, b])).toEqual([a, b]);
	});

	it('drops a short run of zeros between sound', () => {
		const [a, b] = [sound(), sound()];
		expect(filter([a, zeros(), zeros(), b])).toEqual([a, b]);
	});

	it('keeps a run of zeros longer than a dropout, from its start', () => {
		const blocks = [sound(), zeros(), zeros(), zeros(), zeros(), sound()];
		expect(filter(blocks)).toEqual(blocks);
	});

	it('keeps the silence of a muted microphone', () => {
		const blocks = [zeros(), zeros(), zeros(), zeros()];
		expect(filter(blocks)).toHaveLength(4);
	});
});
