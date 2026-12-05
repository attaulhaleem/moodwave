<script lang="ts">
	import { tick } from 'svelte';
	import UarChart from '#lib/charts/UarChart.svelte';
	import ModelReport from '#lib/components/ModelReport.svelte';
	import ModelTable from '#lib/components/ModelTable.svelte';
	import { server } from '#lib/models.svelte.ts';
	import { APP_NAME } from '#lib/site.ts';

	let models = $derived(server.models);
	// The model shown in detail: the first until the visitor picks another.
	let picked = $state('');
	let selected = $derived(models.find((model) => model.id === picked) ?? models[0]);

	/** Show a model's details, scrolling down to them if they are out of sight. */
	async function pick(id: string): Promise<void> {
		picked = id;
		await tick();
		const heading = document.getElementById('report-title');
		if (heading && heading.getBoundingClientRect().top > window.innerHeight * 0.75) {
			const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
			heading.scrollIntoView({ block: 'start', behavior: still ? 'auto' : 'smooth' });
		}
	}
</script>

<svelte:head>
	<title>Models · {APP_NAME}</title>
</svelte:head>

<h1>Meet the models</h1>
<p>Each model was tested on voices it never heard in training. Pick one to see how it did.</p>

{#if server.status === 'ready' && models.length === 0}
	<p>The server has no models loaded.</p>
{:else if selected}
	<ModelTable {models} selected={selected.id} onselect={pick} />

	<p class="note">
		The main score is UAR, unweighted average recall: the share of clips a model got right for
		each emotion, averaged over its emotions. The dashed line is what random guessing would
		score, such as 1 in 8 (13 %) for a model that knows 8 emotions.
	</p>
	<UarChart {models} selected={selected.id} onselect={pick} />

	<ModelReport model={selected} />
{/if}

<style>
	.note {
		margin-top: 2.5rem;
		font-size: 0.9rem;
		color: var(--text-secondary);
		max-width: 40rem;
	}
</style>
