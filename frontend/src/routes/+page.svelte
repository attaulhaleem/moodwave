<script lang="ts">
	import { onMount } from 'svelte';
	import { getModels, type Model } from '#lib/api.ts';
	import Recorder from '#lib/Recorder.svelte';

	let models: Model[] = $state([]);
	let loading = $state(true);
	let errorMessage = $state('');
	let audioUrl = $state('');

	function showRecording(wav: Blob): void {
		// Free the previous recording's address before making a new one.
		if (audioUrl) URL.revokeObjectURL(audioUrl);
		audioUrl = URL.createObjectURL(wav);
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
	<ul>
		{#each models as model (model.id)}
			<li>{model.display_name} ({model.languages.join(', ')})</li>
		{/each}
	</ul>

	<h2>Record</h2>
	<Recorder onrecorded={showRecording} />
	{#if audioUrl}
		<!-- Plays back exactly the file that will be sent for analysis. -->
		<audio controls src={audioUrl}></audio>
	{/if}
{/if}
