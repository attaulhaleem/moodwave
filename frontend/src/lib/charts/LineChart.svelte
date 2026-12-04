<script lang="ts">
	type Props = {
		title: string;
		values: (number | null)[]; // one every `step` seconds; null leaves a gap in the line
		step: number;
		duration: number; // seconds across the chart
		low: number; // the values at the bottom and top edges
		high: number;
		ticks: number[]; // values to mark on the left
		format: (value: number) => string;
		times?: boolean; // show the time axis below
		pointer: number | null; // the index under the pointer, shared with other charts
	};
	let {
		title,
		values,
		step,
		duration,
		low,
		high,
		ticks,
		format,
		times = false,
		pointer = $bindable()
	}: Props = $props();

	// The line is drawn in a 1000 × 100 box, stretched to the chart's size.
	const WIDTH = 1000;
	const HEIGHT = 100;

	let path = $derived.by(() => {
		let d = '';
		let drawing = false; // false after a gap, so the next point starts a new piece
		values.forEach((value, i) => {
			if (value === null) {
				drawing = false;
				return;
			}
			d += `${drawing ? 'L' : 'M'}${x(i * step)},${y(value)} `;
			drawing = true;
		});
		return d;
	});
	let timeTicks = $derived(
		Array.from({ length: Math.floor(duration) + 1 }, (_, second) => second)
	);

	function x(seconds: number): number {
		return (seconds / duration) * WIDTH;
	}

	function y(value: number): number {
		const clamped = Math.min(high, Math.max(low, value));
		return HEIGHT - ((clamped - low) / (high - low)) * HEIGHT;
	}

	/** A value's height on the chart, for CSS. */
	function fromBottom(value: number): string {
		return `${((value - low) / (high - low)) * 100}%`;
	}

	function onpointermove(event: PointerEvent & { currentTarget: HTMLElement }): void {
		const box = event.currentTarget.getBoundingClientRect();
		const seconds = ((event.clientX - box.left) / box.width) * duration;
		pointer = Math.min(values.length - 1, Math.max(0, Math.round(seconds / step)));
	}
</script>

<figure>
	<figcaption>{title}</figcaption>
	<div class="chart">
		<div class="ticks" aria-hidden="true">
			{#each ticks as tick (tick)}
				<span style:bottom={fromBottom(tick)}>{format(tick)}</span>
			{/each}
		</div>

		<div class="plot">
			{#each ticks as tick (tick)}
				<span class="gridline" style:bottom={fromBottom(tick)}></span>
			{/each}
			<svg viewBox="0 0 {WIDTH} {HEIGHT}" preserveAspectRatio="none" aria-hidden="true">
				<path d={path} />
			</svg>
			{#if pointer !== null}
				<span class="crosshair" style:left="{(x(pointer * step) / WIDTH) * 100}%"></span>
			{/if}
			<div
				class="hover"
				role="presentation"
				{onpointermove}
				onpointerleave={() => (pointer = null)}
			></div>
		</div>

		{#if times}
			<div class="times" aria-hidden="true">
				{#each timeTicks as second (second)}
					<span
						class:end={second / duration > 0.97}
						style:left="{(second / duration) * 100}%"
					>
						{second} s
					</span>
				{/each}
			</div>
		{/if}
	</div>
</figure>

<style>
	figure {
		margin: 0 0 0.75rem;
	}

	figcaption {
		font-size: 0.85rem;
		margin-bottom: 0.25rem;
	}

	.chart {
		display: grid;
		grid-template-columns: 3.5rem 1fr;
		grid-template-areas:
			'ticks plot'
			'. times';
		column-gap: 0.5rem;
		font-size: 0.75rem;
		color: var(--text-secondary);
	}

	.ticks {
		grid-area: ticks;
		position: relative;
	}

	.ticks span,
	.times span {
		position: absolute;
		white-space: nowrap;
	}

	.ticks span {
		right: 0;
		transform: translateY(50%);
	}

	.plot {
		grid-area: plot;
		position: relative;
		height: 5rem;
		border-bottom: 1px solid var(--axis);
	}

	.gridline {
		position: absolute;
		left: 0;
		right: 0;
		height: 1px;
		background: var(--hairline);
	}

	svg {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		overflow: visible;
	}

	path {
		fill: none;
		stroke: var(--series-1);
		stroke-width: 2px;
		stroke-linejoin: round;
		stroke-linecap: round;
		vector-effect: non-scaling-stroke; /* 2px however the box is stretched */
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
</style>
