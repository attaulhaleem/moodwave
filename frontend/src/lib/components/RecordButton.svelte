<script lang="ts">
	import { level } from '#lib/analysis/loudness.ts';
	import { MAX_SECONDS } from '#lib/audio/microphone.ts';
	import type { Sound } from '#lib/audio/sound.ts';
	import { seconds as formatSeconds } from '#lib/format.ts';
	import type { Phase } from '#lib/session.svelte.ts';

	type Props = {
		phase: Phase;
		sound: Sound | null; // the sound being recorded, for the level ring
		again: boolean; // true once there is a take
		disabled: boolean; // e.g. no model chosen
		onrecord: () => void;
		onstop: () => void;
	};
	let { phase, sound, again, disabled, onrecord, onstop }: Props = $props();

	let recording = $derived(phase === 'recording');
	let busy = $derived(phase === 'starting' || phase === 'analysing');
	// How loud the voice is right now, from 0 to 1; it sets the size of the ring.
	let loudness = $state(0);
	// Seconds recorded, read on each frame together with the loudness.
	let elapsed = $state(0);

	// While recording, follow the sound on every screen refresh.
	$effect(() => {
		if (!recording || !sound) {
			loudness = 0;
			return;
		}
		const live = sound;
		let frame = requestAnimationFrame(update);
		function update(): void {
			loudness = level(live.recent(0.05));
			elapsed = live.duration;
			frame = requestAnimationFrame(update);
		}
		return () => cancelAnimationFrame(frame);
	});

	function toggle(): void {
		if (recording) onstop();
		else if (!disabled && !busy) onrecord();
	}

	/** Space starts and stops recording, unless a control that uses Space has the focus. */
	function onkeydown(event: KeyboardEvent): void {
		if (event.code !== 'Space' || event.repeat) return;
		const target = event.target as HTMLElement;
		const usesSpace = target.closest(
			'button, input, select, textarea, summary, a, [contenteditable]'
		);
		if (usesSpace) return;
		event.preventDefault(); // otherwise Space scrolls the page
		toggle();
	}
</script>

<svelte:window {onkeydown} />

<div class="record">
	<button
		type="button"
		class:recording
		style:--loudness={loudness}
		onclick={toggle}
		disabled={!recording && (disabled || busy)}
		aria-label={recording ? 'Stop recording' : 'Record'}
	>
		<span class="ring" aria-hidden="true"></span>
		<span class="dot" aria-hidden="true"></span>
	</button>

	<p>
		{#if recording}
			Stop · {formatSeconds(elapsed)} of {MAX_SECONDS} s
		{:else if phase === 'starting'}
			Waiting for the microphone…
		{:else}
			{again ? 'Record again' : 'Record'} · or press Space
		{/if}
	</p>
</div>

<style>
	.record {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.5rem;
	}

	button {
		position: relative;
		width: 5rem;
		height: 5rem;
		border-radius: 50%;
		cursor: pointer;
	}

	button:disabled {
		cursor: not-allowed;
		opacity: 0.5;
	}

	.dot {
		position: absolute;
		inset: 30%;
		border-radius: 50%;
		background: currentColor;
	}

	/* Stop is a square. */
	.recording .dot {
		inset: 34%;
		border-radius: 12%;
	}

	/* The ring grows with the voice: from the button's edge to half its size again. */
	.ring {
		position: absolute;
		inset: -4px;
		border-radius: 50%;
		border: 2px solid currentColor;
		opacity: 0;
		transform: scale(calc(1 + var(--loudness) * 0.5));
	}

	.recording .ring {
		opacity: 0.6;
	}
</style>
