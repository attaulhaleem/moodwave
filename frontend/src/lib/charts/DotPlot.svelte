<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';
	import Marker from '#lib/charts/Marker.svelte';
	import { percent } from '#lib/format.ts';
	import { styleOf } from '#lib/models.svelte.ts';
	import { averageProbabilities } from '#lib/verdict.ts';

	type Props = { predictions: Prediction[]; models: Model[] };
	let { predictions, models }: Props = $props();

	const TICKS = [0, 0.25, 0.5, 0.75, 1];

	// One row per emotion any model knows, the most likely first.
	let rows = $derived(averageProbabilities(predictions));
	let several = $derived(predictions.length > 1);
	// The mark under the pointer, which shows its tooltip.
	let hovered: { label: string; id: string } | null = $state(null);

	/** A model's name; its id if the server's models changed since the page loaded. */
	function nameOf(id: string): string {
		return models.find((model) => model.id === id)?.display_name ?? id;
	}

	/** A model's probability for an emotion, or null if the model doesn't know that emotion. */
	function probabilityOf(prediction: Prediction, label: string): number | null {
		const i = prediction.labels.indexOf(label);
		return i === -1 ? null : prediction.probabilities[i];
	}

	function isHovered(label: string, id: string): boolean {
		return hovered?.label === label && hovered.id === id;
	}
</script>

<figure>
	<figcaption>How each model heard you</figcaption>

	<!-- Hidden from screen readers: the table below holds the same numbers. -->
	<div class="plot" aria-hidden="true">
		<span></span>
		<div class="axis">
			{#each TICKS as tick (tick)}
				<span style:left="{tick * 100}%">{percent(tick)}</span>
			{/each}
		</div>
		<span class="value heading">{several ? 'average' : ''}</span>

		{#each rows as row (row.label)}
			<span class="label">{row.label}</span>
			<div class="track">
				{#each TICKS as tick (tick)}
					<span class="gridline" style:left="{tick * 100}%"></span>
				{/each}
				{#each predictions as prediction (prediction.id)}
					{@const probability = probabilityOf(prediction, row.label)}
					{#if probability !== null}
						<span
							class="mark"
							role="presentation"
							style:left="{probability * 100}%"
							onpointerenter={() =>
								(hovered = { label: row.label, id: prediction.id })}
							onpointerleave={() => (hovered = null)}
						>
							<Marker style={styleOf(prediction.id)} />
							{#if isHovered(row.label, prediction.id)}
								<span class="tooltip">
									<strong>{percent(probability)}</strong>
									{nameOf(prediction.id)}
								</span>
							{/if}
						</span>
					{/if}
				{/each}
			</div>
			<span class="value">{percent(row.probability)}</span>
		{/each}
	</div>

	{#if several}
		<ul class="legend" aria-hidden="true">
			{#each predictions as prediction (prediction.id)}
				<li><Marker style={styleOf(prediction.id)} /> {nameOf(prediction.id)}</li>
			{/each}
		</ul>
	{/if}

	<details>
		<summary>Show as a table</summary>
		<table>
			<thead>
				<tr>
					<th scope="col">Emotion</th>
					{#each predictions as prediction (prediction.id)}
						<th scope="col">{nameOf(prediction.id)}</th>
					{/each}
				</tr>
			</thead>
			<tbody>
				{#each rows as row (row.label)}
					<tr>
						<th scope="row">{row.label}</th>
						{#each predictions as prediction (prediction.id)}
							{@const probability = probabilityOf(prediction, row.label)}
							<td>{probability === null ? '–' : percent(probability)}</td>
						{/each}
					</tr>
				{/each}
			</tbody>
		</table>
	</details>
</figure>

<style>
	figure {
		margin: 1.75rem 0 0;
	}

	figcaption {
		font-weight: 600;
		margin-bottom: 0.5rem;
	}

	/* Three columns: the emotion, its track from 0 to 100 %, and the average. */
	.plot {
		display: grid;
		grid-template-columns: max-content 1fr 3.5rem;
		column-gap: 1rem;
		align-items: center;
	}

	.axis {
		position: relative;
		height: 1.25rem;
		font-size: 0.75rem;
		color: var(--text-secondary);
	}

	.axis span {
		position: absolute;
		transform: translateX(-50%);
		white-space: nowrap;
	}

	.label {
		text-transform: capitalize;
	}

	.track {
		position: relative;
		height: 1.75rem;
	}

	.gridline {
		position: absolute;
		top: 0;
		bottom: 0;
		width: 1px;
		background: var(--hairline);
	}

	/* The mark's hit area is bigger than the marker, so it is easy to point at. */
	.mark {
		position: absolute;
		top: 50%;
		display: grid;
		place-items: center;
		width: 1.5rem;
		height: 1.5rem;
		transform: translate(-50%, -50%);
	}

	.tooltip {
		position: absolute;
		bottom: 100%;
		left: 50%;
		transform: translateX(-50%);
		z-index: 1;
		padding: 0.25rem 0.5rem;
		border: 1px solid var(--hairline);
		border-radius: 0.25rem;
		background: var(--surface);
		font-size: 0.8rem;
		white-space: nowrap;
	}

	.value {
		font-variant-numeric: tabular-nums;
		text-align: right;
	}

	.heading {
		font-size: 0.75rem;
		color: var(--text-secondary);
	}

	.legend {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1rem;
		margin: 0.75rem 0 0;
		padding: 0;
		list-style: none;
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	.legend li {
		display: flex;
		align-items: center;
		gap: 0.4rem;
	}

	details {
		margin-top: 0.5rem;
		font-size: 0.85rem;
	}

	summary {
		cursor: pointer;
		color: var(--text-secondary);
	}

	table {
		margin-top: 0.5rem;
		border-collapse: collapse;
	}

	th,
	td {
		padding: 0.2rem 0.75rem 0.2rem 0;
		text-align: left;
		font-weight: normal;
	}

	tbody th {
		text-transform: capitalize;
	}

	td {
		font-variant-numeric: tabular-nums;
	}
</style>
