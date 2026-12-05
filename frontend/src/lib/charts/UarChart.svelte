<script lang="ts">
	import type { Model } from '#lib/api.ts';
	import Marker from '#lib/charts/Marker.svelte';
	import ScoreBar from '#lib/charts/ScoreBar.svelte';
	import { percent } from '#lib/format.ts';
	import { languageName, languagesOf, modelsFor } from '#lib/languages.ts';
	import { chanceOf } from '#lib/metrics.ts';
	import { styleOf } from '#lib/models.svelte.ts';

	type Props = {
		models: Model[];
		selected: string; // the id of the model shown in detail
		onselect: (id: string) => void; // a click on a model's name picks it
	};
	let { models, selected, onselect }: Props = $props();

	const TICKS = [0, 0.5, 1];

	// One group per language, best model first; a model with several languages is in each.
	let groups = $derived(
		languagesOf(models).map((code) => ({
			code,
			models: [...modelsFor(models, code)].sort((a, b) => (b.uar ?? -1) - (a.uar ?? -1))
		}))
	);
</script>

<figure>
	<figcaption>
		UAR by language
		<!-- The key to the dashed mark on each bar. -->
		<span class="key">
			<span class="tick" aria-hidden="true"></span>What random guessing would score
		</span>
	</figcaption>
	<!-- Name, bar and value side by side; on a narrow screen the name sits above the other two. -->
	<div class="chart">
		<div class="axis" aria-hidden="true">
			{#each TICKS as tick (tick)}
				<span style:left="{tick * 100}%">{percent(tick)}</span>
			{/each}
		</div>

		{#each groups as group (group.code)}
			<h3>{languageName(group.code)}</h3>
			{#each group.models as model (model.id)}
				<button
					class="name"
					aria-pressed={model.id === selected}
					onclick={() => onselect(model.id)}
				>
					<Marker style={styleOf(model.id)} />
					{model.display_name}
				</button>
				<div class="bar">
					{#if model.uar === undefined}
						<span class="missing">no test results yet</span>
					{:else}
						<ScoreBar
							value={model.uar}
							chance={chanceOf(model)}
							colour={styleOf(model.id).colour}
						/>
					{/if}
				</div>
				<span class="value">{model.uar === undefined ? '–' : percent(model.uar)}</span>
			{/each}
		{/each}
	</div>
</figure>

<style>
	figure {
		margin: 1.5rem 0 2.5rem;
		container-type: inline-size; /* the layout below follows the chart's own width */
	}

	figcaption {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: 0.25rem 1rem;
		font-size: 0.85rem;
		margin-bottom: 0.25rem;
	}

	.key {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		color: var(--text-secondary);
	}

	/* The same dashed mark as on the bars. */
	.tick {
		height: 1.1rem;
		border-left: 2px dashed var(--text);
	}

	.chart {
		display: grid;
		grid-template-columns: minmax(0, 15rem) 1fr 3rem;
		align-items: center;
		gap: 0.5rem 0.75rem;
	}

	.name {
		grid-column: 1;
	}

	.axis,
	.bar {
		grid-column: 2;
	}

	.value {
		grid-column: 3;
	}

	/* Too narrow for all three in a row: the name gets a row of its own. */
	@container (max-width: 30rem) {
		.chart {
			grid-template-columns: 1fr 3rem;
			row-gap: 0.25rem;
		}

		.name {
			grid-column: 1 / -1;
		}

		.axis,
		.bar {
			grid-column: 1;
		}

		.value {
			grid-column: 2;
		}
	}

	.axis {
		position: relative;
		height: 1rem;
		font-size: 0.75rem;
		color: var(--text-secondary);
	}

	.axis span {
		position: absolute;
		transform: translateX(-50%);
	}

	.axis span:first-child {
		transform: none;
	}

	.axis span:last-child {
		transform: translateX(-100%);
	}

	h3 {
		grid-column: 1 / -1;
		margin: 0.75rem 0 0;
		font-size: 0.85rem;
		font-weight: normal;
		color: var(--text-secondary);
	}

	.name {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		min-width: 0;
		padding: 0.25rem 0;
		border: none;
		background: none;
		font: inherit;
		text-align: left;
		cursor: pointer;
	}

	.name[aria-pressed='true'] {
		font-weight: 600;
	}

	.missing {
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	.value {
		font-variant-numeric: tabular-nums;
	}
</style>
