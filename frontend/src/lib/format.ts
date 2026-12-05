// A narrow space that never breaks, so "61 %" stays on one line.
const NARROW_SPACE = ' ';

/** A share from 0 to 1 as a whole percentage, e.g. '61 %' for 0.613. */
export function percent(share: number): string {
	return `${Math.round(share * 100)}${NARROW_SPACE}%`;
}

/** A share from 0 to 1 with two decimals, e.g. '0.61' for 0.613. */
export function fraction(share: number): string {
	return share.toFixed(2);
}

/** Seconds with one decimal, e.g. '4.2 s'. */
export function seconds(value: number): string {
	return `${value.toFixed(1)}${NARROW_SPACE}s`;
}

/** A count with its noun, e.g. '1 model' or '3 models'. */
export function count(n: number, noun: string): string {
	return `${n} ${noun}${n === 1 ? '' : 's'}`;
}

/** A frequency, e.g. '430 Hz' or '1.2 kHz'. */
export function frequency(hz: number): string {
	if (hz < 1000) return `${Math.round(hz)}${NARROW_SPACE}Hz`;
	return `${(hz / 1000).toFixed(1).replace(/\.0$/, '')}${NARROW_SPACE}kHz`;
}

/** A level in decibels with a true minus sign, e.g. '−32 dB'. */
export function decibels(db: number): string {
	return `${Math.round(db)}${NARROW_SPACE}dB`.replace('-', '−');
}
