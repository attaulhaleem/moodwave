<script lang="ts">
	import { resolve } from '$app/paths';
	import type { Model, Prediction } from '#lib/api.ts';
	import Marker from '#lib/charts/Marker.svelte';
	import ScoreBar from '#lib/charts/ScoreBar.svelte';
	import { percent } from '#lib/format.ts';
	import { chanceOf, whenItSays } from '#lib/metrics.ts';
	import { factsOf } from '#lib/modelFacts.ts';
	import { styleOf } from '#lib/models.svelte.ts';

	type Props = { predictions: Prediction[]; models: Model[] };
	let { predictions, models }: Props = $props();

	// Each answer with the model that gave it; a model the server no longer has is left out.
	let answers = $derived(
		predictions.flatMap((prediction) => {
			const model = models.find((candidate) => candidate.id === prediction.id);
			return model ? [{ prediction, model }] : [];
		})
	);

	/** The model's three most likely emotions, e.g. "anger 61 %, fear 20 %, neutral 9 %". */
	function topThree(prediction: Prediction): string {
		return prediction.labels
			.map((label, i) => ({ label, probability: prediction.probabilities[i] }))
			.sort((a, b) => b.probability - a.probability)
			.slice(0, 3)
			.map(({ label, probability }) => `${label} ${percent(probability)}`)
			.join(', ');
	}
</script>

<p>Each model's answer, and how far its test results say to trust it.</p>

{#each answers as { prediction, model } (model.id)}
	{@const style = styleOf(model.id)}
	{@const record = whenItSays(model, prediction.top_label)}
	<article>
		<h3><Marker {style} /> {model.display_name}</h3>
		<p class="facts">{factsOf(model)}</p>

		<p>Heard {topThree(prediction)}.</p>
		{#if record}
			<p>
				When it says {prediction.top_label}, it is right
				<strong>{percent(record.right)}</strong> of the time on voices it never heard.
				{#if record.otherwise}Otherwise, the voice was most often {record.otherwise}.{/if}
			</p>
		{:else}
			<p>
				Its test results don't say how often it is right when it says {prediction.top_label}.
			</p>
		{/if}

		{#if model.uar !== undefined}
			<div class="uar">
				<span>UAR</span>
				<ScoreBar value={model.uar} chance={chanceOf(model)} colour={style.colour} />
				<span class="value">{percent(model.uar)}</span>
			</div>
			<p class="note">The dashed line is guessing: {percent(chanceOf(model))}.</p>
		{/if}
	</article>
{/each}

<p class="note">
	UAR is the average of each emotion's hit rate, so rare emotions count as much as common ones. <a
		href={resolve('/evaluation')}
	>
		See every model's test results
	</a>
</p>

<style>
	article {
		margin: 1.5rem 0;
	}

	article p {
		margin: 0.4rem 0;
	}

	h3 {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		margin: 0;
		font-size: 1rem;
	}

	.facts,
	.note {
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	.facts {
		margin-top: 0.15rem;
	}

	.uar {
		display: grid;
		grid-template-columns: 3rem 1fr 3rem;
		gap: 0.5rem;
		align-items: center;
		max-width: 28rem;
		font-size: 0.85rem;
	}

	.value {
		font-variant-numeric: tabular-nums;
	}
</style>
