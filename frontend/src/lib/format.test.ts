import { describe, expect, it } from 'vitest';
import { count, decibels, frequency, percent, seconds } from '#lib/format.ts';

describe('format', () => {
	it('writes numbers with a unit that stays on the same line', () => {
		expect(percent(0.613)).toBe('61 %');
		expect(seconds(4.25)).toBe('4.3 s');
	});

	it('counts with the right noun', () => {
		expect(count(1, 'model')).toBe('1 model');
		expect(count(3, 'model')).toBe('3 models');
	});

	it('writes low frequencies in Hz and high ones in kHz', () => {
		expect(frequency(432.4)).toBe('432 Hz');
		expect(frequency(1000)).toBe('1 kHz');
		expect(frequency(1234)).toBe('1.2 kHz');
	});

	it('writes decibels with a true minus sign', () => {
		expect(decibels(-31.6)).toBe('−32 dB');
	});
});
