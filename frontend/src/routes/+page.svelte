<script lang="ts">
	import { onMount } from 'svelte';
	import { getModels, predict, type Model, type Prediction } from '#lib/api.ts';
	import ModelPicker from '#lib/ModelPicker.svelte';
	import Recorder from '#lib/Recorder.svelte';
	import Results from '#lib/Results.svelte';

	let models: Model[] = $state([]);
	let selectedIds: string[] = $state([]);
	let loading = $state(true);
	let errorMessage = $state('');
	let audioUrl = $state('');
	// Raw: always replaced whole, so Svelte needn't watch each of the spectrogram's numbers.
	let predictions: Prediction[] = $state.raw([]);
	let analysing = $state(false);
	let analysisError = $state('');
	// The models hear only this many seconds from the middle of a recording.
	let speechSeconds = $derived(Math.max(...models.map((model) => model.features.duration_s)));

	async function analyse(wav: Blob): Promise<void> {
		// Free the previous recording's address before making a new one.
		if (audioUrl) URL.revokeObjectURL(audioUrl);
		audioUrl = URL.createObjectURL(wav);

		analysing = true;
		analysisError = '';
		predictions = [];
		try {
			predictions = await predict(wav, selectedIds);
		} catch (error) {
			analysisError = error instanceof Error ? error.message : String(error);
		}
		analysing = false;
	}

	// onMount runs only in the browser, not while SvelteKit renders the page on the server.
	onMount(async () => {
		try {
			models = await getModels();
		} catch (error) {
			errorMessage = error instanceof Error ? error.message : String(error);
		}
		loading = false;
	});
</script>

<h1>Voice Emotion Recognition</h1>

{#if loading}
	<!-- The free server sleeps when unused, and this first request wakes it up. -->
	<p>Connecting to the server… After a quiet spell, it can take up to a minute to wake up.</p>
{:else if errorMessage}
	<p>{errorMessage}</p>
{:else if models.length === 0}
	<p>The server has no models loaded.</p>
{:else}
	<h2>Models</h2>
	<ModelPicker {models} bind:selectedIds />

	<h2>Record</h2>
	<p>Press Record and say one short sentence with feeling, about {speechSeconds} seconds long.</p>
	<!-- No new recording until this one's results are in, so they can't arrive out of order. -->
	<Recorder onrecorded={analyse} disabled={analysing || selectedIds.length === 0} />
	{#if selectedIds.length === 0}
		<p>Choose at least one model to record.</p>
	{/if}
	{#if audioUrl}
		<!-- Plays back exactly the file that was sent for analysis. -->
		<audio controls src={audioUrl}></audio>
	{/if}

	{#if analysing}
		<p>Analysing…</p>
	{:else if analysisError}
		<p>{analysisError}</p>
	{:else if predictions.length > 0}
		<h2>Results</h2>
		<Results {predictions} {models} />
	{/if}
{/if}
