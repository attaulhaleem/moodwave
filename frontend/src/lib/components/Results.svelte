<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';
	import Spectrogram from '#lib/components/Spectrogram.svelte';

	let { predictions, models }: { predictions: Prediction[]; models: Model[] } = $props();

	/** Each label with its probability, most likely first. */
	function ranked(prediction: Prediction): { label: string; probability: number }[] {
		return prediction.labels
			.map((label, i) => ({ label, probability: prediction.probabilities[i] }))
			.sort((a, b) => b.probability - a.probability);
	}
</script>

{#each predictions as prediction (prediction.id)}
	<!-- Missing only if the server's models changed since the page loaded. -->
	{@const model = models.find((model) => model.id === prediction.id)}

	<h3>{model?.display_name ?? prediction.id}</h3>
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

	<figure>
		<Spectrogram spectrogram={prediction.spectrogram} />
		<figcaption>
			What the model heard: up to {model?.features.duration_s ?? 'a few'} seconds from the middle
			of your recording, once the silence at both ends is trimmed. Time runs left to right, low
			pitches are at the bottom, and brighter is louder.
		</figcaption>
	</figure>
{/each}
