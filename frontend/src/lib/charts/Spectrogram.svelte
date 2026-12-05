<script lang="ts">
	import type { Features } from '#lib/api.ts';
	import { bandCentre, melPosition } from '#lib/analysis/mel.ts';
	import { colourTable, paintColumn } from '#lib/charts/colormap.ts';
	import { decibels, frequency, seconds } from '#lib/format.ts';

	type Props = {
		values: number[][]; // the model's input: one row per mel band, lowest first, standardised
		features: Features; // how the model made it
		start: number; // where in the take the picture begins, in seconds
	};
	let { values, features, start }: Props = $props();

	const SHOWN_DB = 80; // the 80 dB below the loudest value; anything quieter looks silent
	const FREQUENCY_TICKS = [500, 1000, 2000, 4000];

	// Undo the standardisation, so the values are dB again.
	let db = $derived(
		values.map((row) => row.map((value) => value * features.std + features.mean))
	);
	let bands = $derived(db.length);
	let frames = $derived(db[0].length);
	let maxHz = $derived(features.sample_rate / 2);
	let frameSeconds = $derived(features.hop_length / features.sample_rate);
	let totalSeconds = $derived(frames * frameSeconds);
	// Whole seconds of the take, counted as on the tape.
	let timeTicks = $derived.by(() => {
		const ticks: number[] = [];
		for (let second = Math.ceil(start); second <= start + totalSeconds; second++) {
			ticks.push(second);
		}
		return ticks;
	});
	let range = $derived.by(() => {
		// A loop, as Math.max(...values) fails in Safari for tens of thousands of values.
		let low = Infinity;
		let high = -Infinity;
		for (const row of db) {
			for (const value of row) {
				low = Math.min(low, value);
				high = Math.max(high, value);
			}
		}
		return { low: Math.max(low, high - SHOWN_DB), high };
	});

	let canvas: HTMLCanvasElement | undefined = $state();
	// The point under the pointer, as a column and a band; null when the pointer is away.
	let pointer: { frame: number; band: number } | null = $state(null);

	// Draw once the canvas exists, and again whenever the spectrogram changes.
	$effect(() => {
		const context = canvas?.getContext('2d');
		if (!canvas || !context) return;
		const image = context.createImageData(frames, bands);
		const table = colourTable(canvas);
		for (let frame = 0; frame < frames; frame++) {
			const column = db.map((row) => row[frame]);
			paintColumn(image, frame, column, range, table);
		}
		context.putImageData(image, 0, 0);
	});

	function onpointermove(event: PointerEvent & { currentTarget: HTMLElement }): void {
		const box = event.currentTarget.getBoundingClientRect();
		const x = (event.clientX - box.left) / box.width;
		const y = (event.clientY - box.top) / box.height;
		pointer = {
			frame: Math.min(frames - 1, Math.max(0, Math.floor(x * frames))),
			band: Math.min(bands - 1, Math.max(0, Math.floor((1 - y) * bands)))
		};
	}
</script>

<figure>
	<div class="chart">
		<div class="frequencies" aria-hidden="true">
			{#each FREQUENCY_TICKS as hz (hz)}
				<span style:bottom="{melPosition(hz, bands, maxHz) * 100}%">{frequency(hz)}</span>
			{/each}
		</div>

		<div
			class="plot"
			role="img"
			aria-label="Spectrogram of the {seconds(
				totalSeconds
			)} the models heard, from {frequency(0)} at the bottom to {frequency(
				maxHz
			)} at the top, {decibels(range.low)} to {decibels(range.high)}."
		>
			<canvas bind:this={canvas} width={frames} height={bands}></canvas>
			{#if pointer}
				<span class="crosshair" style:left="{((pointer.frame + 0.5) / frames) * 100}%"
				></span>
			{/if}
			<!-- Covers the picture to follow the pointer; the readout below says what is there. -->
			<div
				class="hover"
				role="presentation"
				{onpointermove}
				onpointerleave={() => (pointer = null)}
			></div>
		</div>

		<div class="scale" aria-hidden="true">
			<span>{decibels(range.high)}</span>
			<span class="bar"></span>
			<span>{decibels(range.low)}</span>
		</div>

		<div class="times" aria-hidden="true">
			{#each timeTicks as second (second)}
				<span
					class:end={(second - start) / totalSeconds > 0.97}
					style:left="{((second - start) / totalSeconds) * 100}%"
				>
					{second} s
				</span>
			{/each}
		</div>
	</div>

	<p class="readout" aria-hidden="true">
		{#if pointer}
			{seconds(start + pointer.frame * frameSeconds)} ·
			{frequency(bandCentre(pointer.band, bands, maxHz))} ·
			{decibels(db[pointer.band][pointer.frame])}
		{:else}
			Point at the picture to read the time, pitch and loudness.
		{/if}
	</p>
</figure>

<style>
	figure {
		margin: 0;
	}

	/* The frequencies, the picture and its colour scale side by side; the times below. */
	.chart {
		display: grid;
		grid-template-columns: max-content 1fr max-content;
		grid-template-areas:
			'frequencies plot scale'
			'. times .';
		column-gap: 0.5rem;
		font-size: 0.75rem;
		color: var(--text-secondary);
	}

	.frequencies {
		grid-area: frequencies;
		position: relative;
		width: 3.5rem;
	}

	.frequencies span,
	.times span {
		position: absolute;
		white-space: nowrap;
	}

	.frequencies span {
		right: 0;
		transform: translateY(50%);
	}

	.plot {
		grid-area: plot;
		position: relative;
	}

	canvas {
		display: block;
		width: 100%;
		height: 10rem;
		border: 1px solid var(--hairline);
	}

	.crosshair {
		position: absolute;
		top: 0;
		bottom: 0;
		width: 1px;
		background: var(--text);
		pointer-events: none;
	}

	.hover {
		position: absolute;
		inset: 0;
		cursor: crosshair;
	}

	.scale {
		grid-area: scale;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.25rem;
	}

	/* The same ramp as the picture, loud at the top. */
	.bar {
		flex: 1;
		width: 0.75rem;
		border: 1px solid var(--hairline);
		background: linear-gradient(
			to top,
			var(--ramp-0),
			var(--ramp-1),
			var(--ramp-2),
			var(--ramp-3),
			var(--ramp-4),
			var(--ramp-5)
		);
	}

	.times {
		grid-area: times;
		position: relative;
		height: 1.25rem;
	}

	.times span {
		top: 0.2rem;
		transform: translateX(-50%);
	}

	/* The last label ends at the edge instead of sticking out past it. */
	.times .end {
		transform: translateX(-100%);
	}

	.readout {
		margin: 0.25rem 0 0;
		font-size: 0.85rem;
		color: var(--text-secondary);
		font-variant-numeric: tabular-nums;
	}
</style>
