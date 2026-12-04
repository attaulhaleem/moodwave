import { describe, expect, it } from 'vitest';
import { fft, nextPowerOfTwo } from '#lib/analysis/fft.ts';
import { bandCentre, hzToMel, melPosition, melToHz } from '#lib/analysis/mel.ts';
import { BANDS, MAX_HZ, SpectrogramMaker } from '#lib/analysis/spectrogram.ts';

/** A sine wave: `seconds` of `hz` at `amplitude`. */
function sine(hz: number, sampleRate: number, seconds: number, amplitude = 1): Float32Array {
	return Float32Array.from(
		{ length: Math.round(sampleRate * seconds) },
		(_, i) => amplitude * Math.sin((2 * Math.PI * hz * i) / sampleRate)
	);
}

describe('fft', () => {
	it('puts a sine wave in its own bin', () => {
		const n = 64;
		const real = Float64Array.from({ length: n }, (_, i) =>
			Math.cos((2 * Math.PI * 5 * i) / n)
		);
		const imag = new Float64Array(n);
		fft(real, imag);
		const magnitudes = Array.from(real, (re, i) => Math.hypot(re, imag[i]));
		expect(magnitudes[5]).toBeCloseTo(n / 2);
		expect(magnitudes[6]).toBeCloseTo(0);
	});

	it('rounds sizes up to a power of two', () => {
		expect(nextPowerOfTwo(400)).toBe(512);
		expect(nextPowerOfTwo(512)).toBe(512);
	});
});

describe('mel scale', () => {
	it('turns Hz into mel and back', () => {
		expect(melToHz(hzToMel(1234))).toBeCloseTo(1234);
	});

	it('puts each band centre in the middle of its row', () => {
		expect(melPosition(bandCentre(0, BANDS, MAX_HZ), BANDS, MAX_HZ)).toBeCloseTo(0.5 / BANDS);
		expect(melPosition(bandCentre(63, BANDS, MAX_HZ), BANDS, MAX_HZ)).toBeCloseTo(63.5 / BANDS);
	});
});

describe('SpectrogramMaker', () => {
	const maker = new SpectrogramMaker(16_000);

	it('makes a column every 10 ms', () => {
		expect(maker.columnCount(16_000)).toBe(98); // 1 s, less the last window's 25 ms
		expect(maker.columnCount(100)).toBe(0);
	});

	it('shows a sine wave in the band around its frequency, near 0 dB at full scale', () => {
		const column = maker.column(sine(1000, 16_000, 0.1), 0);
		const loudest = column.indexOf(Math.max(...column));
		const centre = bandCentre(loudest, BANDS, MAX_HZ);
		expect(Math.abs(centre - 1000)).toBeLessThan(100);
		expect(column[loudest]).toBeGreaterThan(-12);
		expect(column[0]).toBeLessThan(column[loudest] - 40); // far from 1 kHz, nearly nothing
	});

	it('gives the same picture at any sample rate', () => {
		const at48k = new SpectrogramMaker(48_000).column(sine(1000, 48_000, 0.1), 0);
		const at16k = maker.column(sine(1000, 16_000, 0.1), 0);
		expect(at48k.indexOf(Math.max(...at48k))).toBe(at16k.indexOf(Math.max(...at16k)));
	});
});
