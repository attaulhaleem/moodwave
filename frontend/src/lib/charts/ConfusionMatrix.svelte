<script lang="ts">
	import { RAMP_STEPS, rampStep } from '#lib/charts/colormap.ts';
	import { fraction } from '#lib/format.ts';
	import { rowShares } from '#lib/metrics.ts';

	type Props = {
		labels: string[];
		confusion: number[][]; // counts: rows are true labels, columns predicted, in label order
	};
	let { labels, confusion }: Props = $props();

	// The darkest steps need light text to stay readable.
	const FIRST_DARK_STEP = 4;

	let shares = $derived(rowShares(confusion));
	// The cell under the pointer, which the readout describes.
	let hovered: { actual: number; predicted: number } | null = $state(null);

	function rowTotal(actual: number): number {
		return confusion[actual].reduce((total, n) => total + n, 0);
	}
</script>

<figure>
	<table>
		<thead>
			<tr>
				<td colspan="2" rowspan="2"></td>
				<th scope="colgroup" colspan={labels.length} class="axis">Predicted</th>
			</tr>
			<tr>
				{#each labels as label (label)}
					<th scope="col">{label}</th>
				{/each}
			</tr>
		</thead>
		<tbody>
			{#each labels as label, actual (label)}
				<tr>
					{#if actual === 0}
						<th scope="rowgroup" rowspan={labels.length} class="axis actual">
							<span>Actual</span>
						</th>
					{/if}
					<th scope="row">{label}</th>
					{#each shares[actual] as share, predicted (predicted)}
						{@const step = rampStep(share)}
						<td
							style:background="var(--ramp-{step})"
							class:dark={step >= FIRST_DARK_STEP}
							class:diagonal={actual === predicted}
							onpointerenter={() => (hovered = { actual, predicted })}
							onpointerleave={() => (hovered = null)}
						>
							{confusion[actual][predicted] > 0 ? fraction(share) : ''}
						</td>
					{/each}
				</tr>
			{/each}
		</tbody>
	</table>

	<figcaption>
		<span class="readout" aria-hidden="true">
			{#if hovered}
				{@const { actual, predicted } = hovered}
				{@const clips = confusion[actual][predicted]}
				{@const share = fraction(shares[actual][predicted])}
				Actual {labels[actual]}, predicted {labels[predicted]}: {clips} of
				{rowTotal(actual)} clips ({share})
			{:else}
				{@const first = labels[0]}
				{@const right = fraction(shares[0][0])}
				Each row adds up to 1. For example, of the {first} clips, {right} were predicted
				{first}. The outlined diagonal is where the model was right.
			{/if}
		</span>
		<span class="legend" aria-hidden="true">
			<small>0</small>
			{#each Array.from({ length: RAMP_STEPS }, (_, step) => step) as step (step)}
				<span style:background="var(--ramp-{step})"></span>
			{/each}
			<small>1</small>
		</span>
	</figcaption>
</figure>

<style>
	figure {
		margin: 0;
		overflow-x: auto; /* many emotions on a narrow screen */
	}

	table {
		border-collapse: separate;
		border-spacing: 2px;
		font-size: 0.8rem;
		font-variant-numeric: tabular-nums;
	}

	th {
		font-weight: normal;
		color: var(--text-secondary);
		padding: 0.25rem;
	}

	th[scope='row'] {
		text-align: right;
	}

	/* The names of the axes, darker than the emotions along them. */
	.axis {
		color: var(--text);
	}

	/* A narrow column beside the rows, as wide as its width says: the word in it doesn't count. */
	.actual {
		position: relative;
		width: 2em; /* one line of text is 1.5em high: room on both sides once it is turned */
	}

	/* Turned a quarter to the left around the column's middle, to read upwards. */
	.actual span {
		position: absolute;
		top: 50%;
		left: 50%;
		transform: translate(-50%, -50%) rotate(-90deg);
	}

	tbody td {
		min-width: 3.5rem;
		height: 2.25rem;
		text-align: center;
		color: var(--text);
		box-shadow: inset 0 0 0 1px var(--hairline);
	}

	tbody td.dark {
		color: var(--surface);
	}

	tbody td.diagonal {
		outline: 2px solid var(--text);
		outline-offset: -2px;
	}

	figcaption {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: 0.5rem 1.5rem;
		margin-top: 0.5rem;
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	.legend {
		display: flex;
		align-items: center;
		gap: 2px;
	}

	.legend span {
		width: 1.25rem;
		height: 0.75rem;
		box-shadow: inset 0 0 0 1px var(--hairline);
	}

	.legend small {
		margin: 0 0.4rem;
		font-size: inherit;
	}
</style>
