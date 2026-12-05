<script lang="ts">
	import { melPosition } from '#lib/analysis/mel.ts';
	import type { Window } from '#lib/api.ts';
	import {
		BANDS,
		FLOOR_DB,
		HOP_SECONDS,
		MAX_HZ,
		SpectrogramMaker
	} from '#lib/analysis/spectrogram.ts';
	import { MAX_SECONDS } from '#lib/audio/microphone.ts';
	import type { Sound } from '#lib/audio/sound.ts';
	import { colourTable, paintColumn, type Range } from '#lib/charts/colormap.ts';

	type Props = {
		sound: Sound;
		live: boolean; // still recording: draw the sound as it arrives
		enough: number; // the seconds the models hear, marked on the tape
		playhead?: number | null; // where playback is, in seconds
		heard?: Window[]; // the stretches the models heard, once there are results
	};
	let { sound, live, enough, playhead = null, heard = [] }: Props = $props();

	const COLUMNS = Math.round(MAX_SECONDS / HOP_SECONDS); // 10 s across, one column per 10 ms
	// While recording, the loudest moment isn't known yet, so the colours use a fixed range.
	const LIVE_RANGE: Range = { low: -95, high: -25 };
	const SHOWN_DB = 70; // a finished take shows the 70 dB below its loudest moment
	const FREQUENCY_TICKS = [1000, 2000, 4000];

	// What screen readers say in place of the picture.
	let description = $derived(
		'Spectrogram of your take: time runs left to right, pitch rises from bottom to top, ' +
			'and darker is louder.' +
			(heard.length > 0 ? ' The outlined part is what the models heard.' : '')
	);

	let canvas: HTMLCanvasElement | undefined = $state();
	let elapsed = $state(0);

	// Redraw from the start for a new sound, and once more when recording stops.
	$effect(() => {
		const context = canvas?.getContext('2d');
		if (!canvas || !context) return;
		const painter: Painter = {
			context,
			image: context.createImageData(COLUMNS, BANDS),
			maker: new SpectrogramMaker(sound.sampleRate),
			table: colourTable(canvas)
		};
		if (live) return drawLive(painter);
		drawWhole(painter);
	});

	/** What drawing a sound needs: where to draw, and how to turn it into colours. */
	type Painter = {
		context: CanvasRenderingContext2D;
		image: ImageData;
		maker: SpectrogramMaker;
		table: Uint8ClampedArray;
	};

	/** Draw the sound as it arrives, on every screen refresh. Returns a function that stops. */
	function drawLive({ context, image, maker, table }: Painter): () => void {
		let drawn = 0;
		let frame = requestAnimationFrame(update);
		function update(): void {
			const ready = Math.min(COLUMNS, maker.columnCount(sound.length));
			for (; drawn < ready; drawn++) {
				paintColumn(image, drawn, maker.column(sound.samples, drawn), LIVE_RANGE, table);
			}
			context.putImageData(image, 0, 0);
			elapsed = sound.duration;
			frame = requestAnimationFrame(update);
		}
		return () => cancelAnimationFrame(frame);
	}

	/** Draw a finished sound, its colours scaled to its own loudest moment. */
	function drawWhole({ context, image, maker, table }: Painter): void {
		const count = Math.min(COLUMNS, maker.columnCount(sound.length));
		const columns = Array.from({ length: count }, (_, i) => maker.column(sound.samples, i));
		const loudest = Math.max(...columns.map((column) => Math.max(...column)));
		// A silent take has no loud moment to scale to: the fixed range draws it blank.
		const range = loudest > FLOOR_DB ? { low: loudest - SHOWN_DB, high: loudest } : LIVE_RANGE;
		columns.forEach((column, x) => paintColumn(image, x, column, range, table));
		context.putImageData(image, 0, 0);
		elapsed = sound.duration;
	}

	/** A time as a share of the tape's width, for CSS. */
	function across(seconds: number): string {
		return `${(seconds / MAX_SECONDS) * 100}%`;
	}
</script>

<figure class="tape">
	<div class="plot" role="img" aria-label={description}>
		<canvas bind:this={canvas} width={COLUMNS} height={BANDS}></canvas>
		<div class="mark" style:left={across(enough)}></div>
		{#each heard as [start, end] (`${start}-${end}`)}
			<!-- With one stretch, the rest of the take fades; several would fade each other. -->
			<div
				class="heard"
				class:fade={heard.length === 1}
				style:left={across(start)}
				style:width={across(end - start)}
			>
				<span>heard</span>
			</div>
		{/each}
		{#if playhead !== null}
			<div class="playhead" style:left={across(playhead)}></div>
		{/if}
		{#each FREQUENCY_TICKS as hz (hz)}
			<span class="frequency" style:bottom="{melPosition(hz, BANDS, MAX_HZ) * 100}%">
				{hz / 1000} kHz
			</span>
		{/each}
	</div>
	<div class="time" aria-hidden="true">
		<span style:left="0">0 s</span>
		<span class="enough" style:left={across(enough)}>
			{enough} s{elapsed >= enough ? ' ✓' : ''}
		</span>
		<span style:right="0">{MAX_SECONDS} s</span>
	</div>
</figure>

<style>
	.tape {
		margin: 0;
	}

	.plot {
		position: relative;
		overflow: hidden; /* clips the fade around what the models heard */
	}

	canvas {
		display: block;
		width: 100%;
		height: 6rem;
		background: var(--surface);
		border: 1px solid var(--hairline);
	}

	.mark {
		position: absolute;
		top: 0;
		bottom: 0;
		width: 1px;
		background: var(--axis);
	}

	.heard {
		position: absolute;
		top: 0;
		bottom: 0;
		border: 2px solid var(--text);
		border-radius: 2px;
	}

	/* A shadow wide enough to cover the whole tape fades everything outside the outline. */
	.heard.fade {
		box-shadow: 0 0 0 100vmax color-mix(in srgb, var(--surface) 55%, transparent);
	}

	.heard span {
		position: absolute;
		top: 0.15rem;
		right: 0.2rem;
		padding: 0 0.2rem;
		border-radius: 2px;
		background: color-mix(in srgb, var(--surface) 80%, transparent);
		font-size: 0.7rem;
		line-height: 1.3;
	}

	.playhead {
		position: absolute;
		top: 0;
		bottom: 0;
		width: 2px;
		background: var(--text);
	}

	/* Drawn over the sound, on a pale backdrop so they stay readable. */
	.frequency {
		position: absolute;
		left: 0.25rem;
		padding: 0 0.2rem;
		border-radius: 2px;
		background: color-mix(in srgb, var(--surface) 80%, transparent);
		line-height: 1.3;
		transform: translateY(50%);
		font-size: 0.7rem;
		color: var(--text-secondary);
	}

	.time {
		position: relative;
		height: 1.25rem;
		font-size: 0.75rem;
		color: var(--text-secondary);
	}

	.time span {
		position: absolute;
		top: 0.2rem;
	}

	.enough {
		transform: translateX(-50%);
	}
</style>
