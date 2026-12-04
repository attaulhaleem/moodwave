<script lang="ts">
	import { predict, type Prediction } from '#lib/api.ts';
	import { server } from '#lib/models.svelte.ts';
	import ModelPicker from '#lib/ModelPicker.svelte';
	import Recorder from '#lib/Recorder.svelte';
	import Results from '#lib/Results.svelte';

	let models = $derived(server.models);
	let selectedIds: string[] = $state([]);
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
</script>

<svelte:head>
	<title>Voice Emotion Recognition</title>
</svelte:head>

<h1>How do you sound?</h1>

<!-- While the server is waking up, or can't be reached, the layout says so. -->
{#if server.status === 'ready' && models.length === 0}
	<p>The server has no models loaded.</p>
{:else if server.status === 'ready'}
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
