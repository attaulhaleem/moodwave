<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';

	let { predictions, models }: { predictions: Prediction[]; models: Model[] } = $props();

	/** The model's name, or its id if the model list doesn't have it. */
	function modelName(id: string): string {
		return models.find((model) => model.id === id)?.display_name ?? id;
	}

	/** Each label with its probability, most likely first. */
	function ranked(prediction: Prediction): { label: string; probability: number }[] {
		return prediction.labels
			.map((label, i) => ({ label, probability: prediction.probabilities[i] }))
			.sort((a, b) => b.probability - a.probability);
	}
</script>

{#each predictions as prediction (prediction.id)}
	<h3>{modelName(prediction.id)}</h3>
	<p>Most likely: <strong>{prediction.top_label}</strong></p>
	<table>
		<tbody>
			{#each ranked(prediction) as { label, probability } (label)}
				<tr>
					<td>{label}</td>
					<td><meter value={probability} aria-label={label}></meter></td>
					<td>{Math.round(probability * 100)}%</td>
				</tr>
			{/each}
		</tbody>
	</table>
{/each}
