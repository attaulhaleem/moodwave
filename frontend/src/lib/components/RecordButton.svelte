<script lang="ts">
	import { MAX_SECONDS } from '#lib/audio/microphone.ts';
	import type { Phase } from '#lib/session.svelte.ts';

	type Props = {
		phase: Phase;
		seconds: number; // recorded so far
		disabled: boolean; // e.g. no model chosen
		onrecord: () => void;
		onstop: () => void;
	};
	let { phase, seconds, disabled, onrecord, onstop }: Props = $props();
</script>

{#if phase === 'recording'}
	<button onclick={onstop}>Stop · {seconds.toFixed(1)} of {MAX_SECONDS} s</button>
{:else}
	<button onclick={onrecord} disabled={disabled || phase === 'starting' || phase === 'analysing'}>
		Record
	</button>
{/if}
