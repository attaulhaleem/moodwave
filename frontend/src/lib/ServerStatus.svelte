<script lang="ts">
	import { onMount } from 'svelte';
	import { loadModels, server } from '#lib/models.svelte.ts';

	// A quick answer needs no message, so the waiting message shows only after a second.
	let slow = $state(false);
	onMount(() => {
		const timer = setTimeout(() => (slow = true), 1000);
		return () => clearTimeout(timer);
	});
</script>

{#if server.status === 'loading' && slow}
	<!-- The free server sleeps when unused, and the first request wakes it up. -->
	<p role="status">Waking up the server… up to a minute.</p>
{:else if server.status === 'failed'}
	<p role="alert">
		{server.error}
		<button onclick={loadModels}>Retry</button>
	</p>
{/if}
