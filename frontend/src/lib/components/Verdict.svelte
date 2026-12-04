<script lang="ts">
	import { onMount } from 'svelte';
	import type { Prediction } from '#lib/api.ts';
	import { percent } from '#lib/format.ts';
	import { verdictOf } from '#lib/verdict.ts';

	let { predictions }: { predictions: Prediction[] } = $props();

	let verdict = $derived(verdictOf(predictions));

	// e.g. "All 3 models agree", or "2 of 3 models · 1 hears fear".
	let agreement = $derived.by(() => {
		const { votes, total, probability, others } = verdict;
		if (total === 1) return `${percent(probability)} probability`;
		if (votes === total) return total === 2 ? 'Both models agree' : `All ${total} models agree`;
		const rest = others.map(
			(other) => `${other.votes} ${other.votes === 1 ? 'hears' : 'hear'} ${other.label}`
		);
		return [`${votes} of ${total} models`, ...rest].join(' · ');
	});

	let element: HTMLElement | undefined = $state();

	// Bring the answer into view when it arrives, e.g. on a phone, where it starts off screen.
	onMount(() => element?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }));
</script>

<div class="verdict" bind:this={element}>
	<p class="label">{verdict.label}</p>
	<p class="agreement">{agreement}</p>
</div>

<style>
	.label {
		margin: 0;
		font-size: 3rem;
		font-weight: 600;
		text-transform: capitalize;
	}

	.agreement {
		margin: 0;
		color: var(--text-secondary);
	}
</style>
