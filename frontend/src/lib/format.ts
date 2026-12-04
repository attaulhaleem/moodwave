// A narrow space that never breaks, so "61 %" stays on one line.
const NARROW_SPACE = ' ';

/** A share from 0 to 1 as a whole percentage, e.g. '61 %' for 0.613. */
export function percent(share: number): string {
	return `${Math.round(share * 100)}${NARROW_SPACE}%`;
}

/** Seconds with one decimal, e.g. '4.2 s'. */
export function seconds(value: number): string {
	return `${value.toFixed(1)}${NARROW_SPACE}s`;
}

/** A count with its noun, e.g. '1 model' or '3 models'. */
export function count(n: number, noun: string): string {
	return `${n} ${noun}${n === 1 ? '' : 's'}`;
}
