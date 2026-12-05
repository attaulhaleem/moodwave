/**
 * The fast Fourier transform, in place: `real` and `imag` hold the signal on the way in and its
 * spectrum on the way out. Their length must be a power of two.
 */
export function fft(real: Float64Array, imag: Float64Array): void {
	const n = real.length;

	// Put the samples in bit-reversed order, so the steps below can work in place.
	for (let i = 1, j = 0; i < n; i++) {
		let bit = n >> 1;
		for (; j & bit; bit >>= 1) j ^= bit;
		j ^= bit;
		if (i < j) {
			[real[i], real[j]] = [real[j], real[i]];
			[imag[i], imag[j]] = [imag[j], imag[i]];
		}
	}

	// Combine ever larger transforms: pairs of 1-point ones into 2-point ones, then 4, 8, … n.
	for (let size = 2; size <= n; size *= 2) {
		const half = size / 2;
		for (let k = 0; k < half; k++) {
			const angle = (-2 * Math.PI * k) / size;
			const cos = Math.cos(angle);
			const sin = Math.sin(angle);
			for (let even = k; even < n; even += size) {
				const odd = even + half;
				const oddReal = cos * real[odd] - sin * imag[odd];
				const oddImag = cos * imag[odd] + sin * real[odd];
				real[odd] = real[even] - oddReal;
				imag[odd] = imag[even] - oddImag;
				real[even] += oddReal;
				imag[even] += oddImag;
			}
		}
	}
}

/** The smallest power of two that is at least n. */
export function nextPowerOfTwo(n: number): number {
	return 2 ** Math.ceil(Math.log2(n));
}
