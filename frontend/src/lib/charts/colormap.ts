// Colours for spectrograms and heatmaps: a ramp from low to high, read from the page's CSS
// (--ramp-0 to --ramp-5) so the colours live in one place.

export const RAMP_STEPS = 6;
const TABLE_SIZE = 256;

type Rgb = [number, number, number];

/** A range of values to colour: `low` and below get the quietest colour, `high` and above the loudest. */
export type Range = { low: number; high: number };

/** Which of the ramp's colours, from 0 (lightest) to 5 (darkest), a level from 0 to 1 is nearest. */
export function rampStep(level: number): number {
	return Math.round(Math.min(1, Math.max(0, level)) * (RAMP_STEPS - 1));
}

/** The ramp blended into 256 colours, red, green and blue in turn, for fast drawing. */
export function colourTable(element: Element): Uint8ClampedArray {
	const style = getComputedStyle(element);
	const stops = Array.from({ length: RAMP_STEPS }, (_, i) =>
		parseHex(style.getPropertyValue(`--ramp-${i}`))
	);
	const table = new Uint8ClampedArray(TABLE_SIZE * 3);
	for (let i = 0; i < TABLE_SIZE; i++) table.set(blend(stops, i / (TABLE_SIZE - 1)), i * 3);
	return table;
}

/**
 * Paint one column of a spectrogram into an image: values[0] is the lowest band, drawn at the
 * bottom. The image is one pixel per value.
 */
export function paintColumn(
	image: ImageData,
	x: number,
	values: ArrayLike<number>,
	range: Range,
	table: Uint8ClampedArray
): void {
	const height = values.length;
	const span = range.high - range.low;
	for (let band = 0; band < height; band++) {
		// A flat picture, all one value, gets the quietest colour.
		const level = span > 0 ? (values[band] - range.low) / span : 0;
		const entry = Math.round(Math.min(1, Math.max(0, level)) * (TABLE_SIZE - 1)) * 3;
		const pixel = ((height - 1 - band) * image.width + x) * 4;
		image.data.set([table[entry], table[entry + 1], table[entry + 2], 255], pixel);
	}
}

/** The colour at `level` (0 to 1) along the stops, blended from the two nearest. */
function blend(stops: Rgb[], level: number): Rgb {
	const position = level * (stops.length - 1);
	const i = Math.min(Math.floor(position), stops.length - 2);
	const mix = position - i;
	const [from, to] = [stops[i], stops[i + 1]];
	return [0, 1, 2].map((c) => Math.round(from[c] + (to[c] - from[c]) * mix)) as Rgb;
}

/**
 * '#1b64be' as [27, 100, 190]; short forms like '#fff', which the production build makes, too.
 * A missing colour shows as mid grey, so it is easy to spot.
 */
export function parseHex(hex: string): Rgb {
	let digits = hex.trim().replace(/^#/, '');
	if (/^[0-9a-f]{3}$/i.test(digits)) digits = [...digits].map((digit) => digit + digit).join('');
	if (!/^[0-9a-f]{6}$/i.test(digits)) return [128, 128, 128];
	return [0, 2, 4].map((i) => parseInt(digits.slice(i, i + 2), 16)) as Rgb;
}
