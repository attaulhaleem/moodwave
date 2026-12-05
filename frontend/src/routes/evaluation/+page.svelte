<script lang="ts">
	import UarChart from '#lib/charts/UarChart.svelte';
	import ModelReport from '#lib/components/ModelReport.svelte';
	import ModelTable from '#lib/components/ModelTable.svelte';
	import { server } from '#lib/models.svelte.ts';
	import { APP_NAME } from '#lib/site.ts';

	let models = $derived(server.models);
	// The model shown in detail: the first until the visitor picks another.
	let picked = $state('');
	let selected = $derived(models.find((model) => model.id === picked) ?? models[0]);

	function pick(id: string): void {
		picked = id;
	}
</script>

<svelte:head>
	<title>Evaluation · {APP_NAME}</title>
</svelte:head>

<h1>How well do the models work?</h1>
<p>Every number comes from speakers the models never heard.</p>

{#if server.status === 'ready' && models.length === 0}
	<p>The server has no models loaded.</p>
{:else if selected}
	<p class="note">
		<strong>UAR</strong> (unweighted average recall) is the average of each emotion's hit rate, so
		rare emotions count as much as common ones. The dashed line is what guessing would get: one in
		the number of emotions the model knows.
	</p>

	<UarChart {models} selected={selected.id} onselect={pick} />
	<ModelTable {models} selected={selected.id} onselect={pick} />
	<ModelReport model={selected} />
{/if}

<style>
	.note {
		font-size: 0.9rem;
		color: var(--text-secondary);
		max-width: 40rem;
	}
</style>
