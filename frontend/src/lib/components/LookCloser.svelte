<script lang="ts">
	import type { Model, Prediction } from '#lib/api.ts';
	import Spectrogram from '#lib/charts/Spectrogram.svelte';
	import Tabs from '#lib/components/Tabs.svelte';
	import { inputGroups } from '#lib/inputs.ts';

	type Props = { predictions: Prediction[]; models: Model[] };
	let { predictions, models }: Props = $props();

	const TABS = [{ id: 'spectrogram', label: 'Spectrogram' }];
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
					What the models heard: the middle of your take, once the silence at both ends is
					trimmed, with pitch on the mel scale, spaced the way we hear it.
				</p>
				{#each groups as group (group.prediction.id)}
					{#if groups.length > 1}
						<h3>{group.names.join(', ')}</h3>
					{/if}
					<Spectrogram values={group.prediction.spectrogram} features={group.features} />
				{/each}
			{/if}
		{/snippet}
	</Tabs>
</section>
