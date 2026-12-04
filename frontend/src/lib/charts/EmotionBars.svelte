<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';
	import Marker from '#lib/charts/Marker.svelte';
	import { percent } from '#lib/format.ts';
	import { styleOf } from '#lib/models.svelte.ts';
	import { emotionRows, type EmotionRow } from '#lib/verdict.ts';

	type Props = { predictions: Prediction[]; models: Model[] };
	let { predictions, models }: Props = $props();

	// Room after the longest bar for its value, e.g. "100 %".
	const VALUE_ROOM = '3.5rem';

	let rows = $derived(emotionRows(predictions));
	// The longest bar fills the row, so small differences show; the numbers give the values.
	let longest = $derived(Math.max(...rows.map((row) => row.probability)));
	let several = $derived(predictions.length > 1);
	// The part under the pointer, which shows its tooltip.
	let hovered: { label: string; id: string } | null = $state(null);

	/** A model's name; its id if the server's models changed since the page loaded. */
	function nameOf(id: string): string {
		return models.find((model) => model.id === id)?.display_name ?? id;
	}

	/** What a screen reader says after the emotion, e.g. "30 % on average: CNN 40 %, ResNet 20 %". */
	function description(row: EmotionRow): string {
		if (!several) return percent(row.probability);
		const parts = row.parts.map((part) => `${nameOf(part.id)} ${percent(part.probability)}`);
		return `${percent(row.probability)} on average: ${parts.join(', ')}`;
	}
</script>

<figure>
	<figcaption>
		How the {several ? 'models' : 'model'} heard you
		{#if several}
			<small>Each bar is the average; each colour is one model's part of it.</small>
		{/if}
	</figcaption>

	<ol>
		{#each rows as row (row.label)}
			<li>
				<span class="label">
					{row.label}<span class="visually-hidden">: {description(row)}</span>
				</span>
				<!-- The bar repeats the words above, so screen readers skip it. -->
				<div class="bar" aria-hidden="true">
					{#each row.parts as part, i (part.id)}
						<span
							class="part"
							class:end={i === row.parts.length - 1}
							role="presentation"
							style:width="calc((100% - {VALUE_ROOM}) * {part.share / longest})"
							style:background={styleOf(part.id).colour}
							onpointerenter={() => (hovered = { label: row.label, id: part.id })}
							onpointerleave={() => (hovered = null)}
						>
							{#if hovered?.label === row.label && hovered.id === part.id}
								<span class="tooltip">
									<strong>{percent(part.probability)}</strong>
									{nameOf(part.id)}
								</span>
							{/if}
						</span>
					{/each}
					<span class="value">{percent(row.probability)}</span>
				</div>
			</li>
		{/each}
	</ol>

	{#if several}
		<ul class="legend" aria-hidden="true">
			{#each predictions as prediction (prediction.id)}
				<li><Marker style={styleOf(prediction.id)} /> {nameOf(prediction.id)}</li>
			{/each}
		</ul>
	{/if}
</figure>

<style>
	figure {
		margin: 1.75rem 0 0;
	}

	figcaption {
		margin-bottom: 0.5rem;
		font-weight: 600;
	}

	small {
		display: block;
		font-size: 0.85rem;
		font-weight: normal;
		color: var(--text-secondary);
	}

	ol {
		margin: 0;
		padding: 0;
		list-style: none;
	}

	li {
		display: grid;
		grid-template-columns: 6.5rem 1fr;
		align-items: center;
		height: 1.75rem;
	}

	.label {
		text-transform: capitalize;
	}

	.bar {
		display: flex;
		align-items: center;
		gap: 2px; /* a sliver of page between the models' parts */
		height: 0.9rem;
	}

	.part {
		position: relative;
		flex: none;
		height: 100%;
	}

	/* Rounded at the data end only. */
	.part.end {
		border-radius: 0 4px 4px 0;
	}

	.value {
		margin-left: 0.4rem;
		font-size: 0.85rem;
		font-variant-numeric: tabular-nums;
		color: var(--text-secondary);
		white-space: nowrap;
	}

	.tooltip {
		position: absolute;
		bottom: calc(100% + 0.35rem);
		left: 50%;
		transform: translateX(-50%);
		z-index: 1;
		padding: 0.25rem 0.5rem;
		border: 1px solid var(--hairline);
		border-radius: 0.25rem;
		background: var(--surface);
		font-size: 0.8rem;
		white-space: nowrap;
		pointer-events: none;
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
		height: auto;
	}
</style>
