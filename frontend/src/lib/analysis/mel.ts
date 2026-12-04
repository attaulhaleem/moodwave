// The mel scale spaces frequencies the way we hear pitch: equal steps sound equally far apart.
// The formula is the one torchaudio uses for the models' spectrograms (HTK).

export function hzToMel(hz: number): number {
	return 2595 * Math.log10(1 + hz / 700);
}

export function melToHz(mel: number): number {
	return 700 * (10 ** (mel / 2595) - 1);
}

/**
 * The frequencies, in Hz, that split 0 Hz to maxHz into `bands` overlapping mel bands, as in
 * torchaudio: band i spans points i to i + 2 and is centred on point i + 1.
 */
export function melPoints(bands: number, maxHz: number): number[] {
	const top = hzToMel(maxHz);
	return Array.from({ length: bands + 2 }, (_, i) => melToHz((top * i) / (bands + 1)));
}

/**
 * Where a frequency sits on a spectrogram of `bands` mel bands up to maxHz, from 0 (the
 * bottom edge) to 1 (the top edge). Band i fills the rows from i / bands to (i + 1) / bands.
 */
export function melPosition(hz: number, bands: number, maxHz: number): number {
	const band = (hzToMel(hz) / hzToMel(maxHz)) * (bands + 1) - 1; // 0 at the lowest band's centre
	return (band + 0.5) / bands;
}

/** The centre frequency of band i, in Hz. */
export function bandCentre(band: number, bands: number, maxHz: number): number {
	return melPoints(bands, maxHz)[band + 1];
}
