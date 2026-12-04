<script lang="ts">
	import { sentencesFor } from '#lib/sentences.ts';

	let { language }: { language: string } = $props();

	let sentences = $derived(sentencesFor(language));
	let index = $state(0);
	// Wraps around, and stays in range when a language with fewer sentences is chosen.
	let sentence = $derived(sentences[index % sentences.length]);
</script>

<p>
	Try: <q>{sentence}</q>
	<button type="button" onclick={() => index++}>Another</button>
</p>
