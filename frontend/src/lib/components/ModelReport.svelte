<script lang="ts">
	import type { Model } from '#lib/api.ts';
	import ConfusionMatrix from '#lib/charts/ConfusionMatrix.svelte';
	import Marker from '#lib/charts/Marker.svelte';
	import { percent } from '#lib/format.ts';
	import { languageName } from '#lib/languages.ts';
	import { chanceOf } from '#lib/metrics.ts';
	import { factsOf } from '#lib/modelFacts.ts';
	import { styleOf } from '#lib/models.svelte.ts';

	let { model }: { model: Model } = $props();

	// Each score with its name; a dash when the manifest doesn't give it.
	let scores = $derived([
		{ name: 'UAR', value: model.uar },
		{ name: 'Accuracy', value: model.accuracy },
		{ name: 'Macro-F1', value: model.macro_f1 },
		{ name: 'Guessing', value: chanceOf(model) }
	]);
</script>

<section aria-labelledby="report-title">
	<h2 id="report-title"><Marker style={styleOf(model.id)} /> {model.display_name}</h2>
	<p class="facts">
		{factsOf(model)} · {model.languages.map(languageName).join(', ')}
		{#if model.corpora.length > 0}· trained on {model.corpora.join(', ')}{/if}
	</p>

	<p>
		{model.evaluation ?? "Its manifest doesn't say how it was tested."}
		{#if model.test_speakers}Tested on {model.test_speakers} speakers.{/if}
	</p>

	<dl class="scores">
		{#each scores as score (score.name)}
			<div>
				<dt>{score.name}</dt>
				<dd>{score.value === undefined ? '–' : percent(score.value)}</dd>
			</div>
		{/each}
	</dl>

	<h3>Which emotions it mixes up</h3>
	{#if model.confusion}
		<ConfusionMatrix labels={model.labels} confusion={model.confusion} />
	{:else}
		<p class="facts">Its manifest has no confusion matrix yet.</p>
	{/if}
</section>

<style>
	h2 {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}

	.facts {
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	.scores {
		display: flex;
		flex-wrap: wrap;
		gap: 1rem 2.5rem;
		margin: 1rem 0 1.5rem;
	}

	dt {
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	dd {
		margin: 0;
		font-size: 1.25rem;
		font-weight: 600;
		font-variant-numeric: tabular-nums;
	}

	h3 {
		font-size: 1rem;
	}
</style>
