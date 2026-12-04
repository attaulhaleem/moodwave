<script lang="ts">
	let { spectrogram }: { spectrogram: number[][] } = $props();

	let canvas: HTMLCanvasElement | undefined = $state();

	// Draw once the canvas exists, and again whenever the spectrogram changes.
	$effect(() => {
		if (canvas) draw(canvas, spectrogram);
	});

	// Matplotlib's "viridis" colours, from quiet (dark purple) to loud (yellow).
	const COLOURS = [
		[68, 1, 84],
		[59, 82, 139],
		[33, 145, 140],
		[94, 201, 98],
		[253, 231, 37]
	];

	/** One pixel per value: time from left to right, the lowest band at the bottom. */
	function draw(canvas: HTMLCanvasElement, rows: number[][]): void {
		const bands = rows.length;
		const frames = rows[0].length;
		const values = rows.flat();
		const low = values.reduce((a, b) => Math.min(a, b));
		const high = values.reduce((a, b) => Math.max(a, b));

		const image = new ImageData(frames, bands);
		for (let band = 0; band < bands; band++) {
			const y = bands - 1 - band; // the image's top row is the highest band
			for (let frame = 0; frame < frames; frame++) {
				// 0 for the quietest value in this spectrogram, 1 for the loudest; all 0 if it's flat.
				const level = high > low ? (rows[band][frame] - low) / (high - low) : 0;
				image.data.set([...colour(level), 255], (y * frames + frame) * 4); // red, green, blue, opacity
			}
		}
		canvas.getContext('2d')?.putImageData(image, 0, 0);
	}

	/** The colour for a level from 0 to 1, blended from the two nearest COLOURS. */
	function colour(level: number): number[] {
		const position = level * (COLOURS.length - 1);
		const i = Math.min(Math.floor(position), COLOURS.length - 2);
		const mix = position - i;
		return COLOURS[i].map((value, c) => Math.round(value + (COLOURS[i + 1][c] - value) * mix));
	}
</script>

<canvas bind:this={canvas} width={spectrogram[0].length} height={spectrogram.length}></canvas>

<style>
	canvas {
		display: block;
		width: 100%;
		max-width: 40rem;
		height: 8rem;
	}
</style>
