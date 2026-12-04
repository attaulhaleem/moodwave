<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';
	import type { Sound } from '#lib/audio/sound.ts';
	import Spectrogram from '#lib/charts/Spectrogram.svelte';
	import Expander from '#lib/components/Expander.svelte';
	import ModelNotes from '#lib/components/ModelNotes.svelte';
	import PitchLoudness from '#lib/components/PitchLoudness.svelte';
	import { seconds } from '#lib/format.ts';
	import { heardWindows, inputGroups } from '#lib/inputs.ts';
	import { verdictOf } from '#lib/verdict.ts';

	type Props = {
		predictions: Prediction[];
		models: Model[];
		sound: Sound; // the take, decoded
	};
	let { predictions, models, sound }: Props = $props();

	// Usually one picture: models made the same way see the same spectrogram.
	let groups = $derived(inputGroups(predictions, models));
	let windows = $derived(heardWindows(predictions));
	// One model is "the model"; several are "the models", each one in turn.
	let several = $derived(predictions.length > 1);
	let heardTitle = $derived(`What the ${several ? 'models' : 'model'} heard`);
	let trustTitle = $derived(`How far to trust ${several ? 'each model' : 'the model'}`);
	let trustSummary = $derived(
		`What ${several ? 'each model' : 'the model'} said, next to how it did with voices it never heard`
	);

	// e.g. "The spectrogram of your take from 0.4 s to 3.4 s".
	let heardSummary = $derived(
		windows.length === 1
			? `The spectrogram of your take from ${seconds(windows[0][0])} to ${seconds(windows[0][1])}`
			: 'The spectrogram of your take that each model was given'
	);
</script>

<section aria-labelledby="behind-the-verdict">
	<h2 id="behind-the-verdict">Behind the verdict</h2>

	<Expander title={heardTitle} summary={heardSummary} open={true}>
		<p>
			The part outlined on your take above: its middle, once the silence at both ends is
			trimmed. Pitch is on the mel scale, spaced the way we hear it.
		</p>
		{#each groups as group (group.prediction.id)}
			{#if groups.length > 1}
				<h3>{group.names.join(', ')}</h3>
			{/if}
			<Spectrogram values={group.prediction.spectrogram} features={group.features} />
		{/each}
	</Expander>

	<Expander
		title="Your pitch and loudness"
		summary="How high and how strongly you spoke, moment by moment"
	>
		<PitchLoudness {sound} emotion={verdictOf(predictions).label} />
	</Expander>

	<Expander title={trustTitle} summary={trustSummary}>
		<ModelNotes {predictions} {models} />
	</Expander>
</section>

<style>
	h2 {
		margin-bottom: 0;
	}

	p {
		margin-top: 0;
	}
</style>
