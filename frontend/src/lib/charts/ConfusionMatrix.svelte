<script lang="ts">
	import { RAMP_STEPS, rampStep } from '#lib/charts/colormap.ts';
	import { percent } from '#lib/format.ts';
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
	let hovered: { spoken: number; said: number } | null = $state(null);

	function rowTotal(spoken: number): number {
		return confusion[spoken].reduce((total, n) => total + n, 0);
	}
</script>

<figure>
	<table>
		<thead>
			<tr>
				<td></td>
				<th scope="colgroup" colspan={labels.length}>Said</th>
			</tr>
			<tr>
				<th scope="col" class="corner">Spoken</th>
				{#each labels as label (label)}
					<th scope="col">{label}</th>
				{/each}
			</tr>
		</thead>
		<tbody>
			{#each labels as label, spoken (label)}
				<tr>
					<th scope="row">{label}</th>
					{#each shares[spoken] as share, said (said)}
						{@const step = rampStep(share)}
						<td
							style:background="var(--ramp-{step})"
							class:dark={step >= FIRST_DARK_STEP}
							class:diagonal={spoken === said}
							onpointerenter={() => (hovered = { spoken, said })}
							onpointerleave={() => (hovered = null)}
						>
							{confusion[spoken][said] > 0 ? percent(share) : ''}
						</td>
					{/each}
				</tr>
			{/each}
		</tbody>
	</table>

	<figcaption>
		<span class="readout" aria-hidden="true">
			{#if hovered}
				{@const { spoken, said } = hovered}
				Spoken {labels[spoken]}, said {labels[said]}: {confusion[spoken][said]} of
				{rowTotal(spoken)} clips ({percent(shares[spoken][said])})
			{:else}
				Each row is the emotion spoken, split by what the model said. The outlined diagonal
				is each emotion's hit rate.
			{/if}
		</span>
		<span class="legend" aria-hidden="true">
			{#each Array.from({ length: RAMP_STEPS }, (_, step) => step) as step (step)}
				<span style:background="var(--ramp-{step})"></span>
			{/each}
			<small>0 % to 100 % of the row</small>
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

	th[scope='row'],
	.corner {
		text-align: right;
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
		margin-left: 0.5rem;
		font-size: inherit;
	}
</style>
