<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';
	import type { Sound } from '#lib/audio/sound.ts';
	import Spectrogram from '#lib/charts/Spectrogram.svelte';
	import ModelNotes from '#lib/components/ModelNotes.svelte';
	import PitchLoudness from '#lib/components/PitchLoudness.svelte';
	import Tabs from '#lib/components/Tabs.svelte';
	import { inputGroups } from '#lib/inputs.ts';
	import { verdictOf } from '#lib/verdict.ts';

	type Props = {
		predictions: Prediction[];
		models: Model[];
		sound: Sound; // the take, decoded
	};
	let { predictions, models, sound }: Props = $props();

	const TABS = [
		{ id: 'spectrogram', label: 'Spectrogram' },
		{ id: 'voice', label: 'Pitch & loudness' },
		{ id: 'models', label: 'Models' }
	];
	let selected = $state('spectrogram');

	// Usually one picture: models made the same way see the same spectrogram.
	let groups = $derived(inputGroups(predictions, models));
</script>

<section aria-labelledby="look-closer">
	<h2 id="look-closer">Look closer</h2>
	<Tabs label="Details" tabs={TABS} bind:selected>
		{#snippet panel(tab: string)}
			{#if tab === 'spectrogram'}
				<p>
					What the models heard, outlined on your take above: its middle, once the silence
					at both ends is trimmed, with pitch on the mel scale, spaced the way we hear it.
				</p>
				{#each groups as group (group.prediction.id)}
					{#if groups.length > 1}
						<h3>{group.names.join(', ')}</h3>
					{/if}
					<Spectrogram values={group.prediction.spectrogram} features={group.features} />
				{/each}
			{:else if tab === 'voice'}
				<PitchLoudness {sound} emotion={verdictOf(predictions).label} />
			{:else if tab === 'models'}
				<ModelNotes {predictions} {models} />
			{/if}
		{/snippet}
	</Tabs>
</section>
