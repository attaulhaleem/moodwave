<script lang="ts">
	import type { Window } from '#lib/api.ts';
	import type { Sound } from '#lib/audio/sound.ts';
	import Tape from '#lib/components/Tape.svelte';
	import { seconds } from '#lib/format.ts';

	type Props = {
		sound: Sound;
		live: boolean; // still recording
		enough: number; // the seconds the models hear
		url: string | null; // the take's file, once there is one to play
		heard: Window[]; // the stretches the models heard, once there are results
	};
	let { sound, live, enough, url, heard }: Props = $props();

	let audio: HTMLAudioElement | undefined = $state();
	let paused = $state(true);
	// Where playback is, in seconds; null hides the playhead.
	let playhead: number | null = $state(null);

	// A new take starts with no playhead.
	$effect(() => {
		if (url) playhead = null;
	});

	// While playing, move the playhead on every screen refresh.
	$effect(() => {
		if (paused || !audio) return;
		const element = audio;
		let frame = requestAnimationFrame(update);
		function update(): void {
			playhead = element.currentTime;
			frame = requestAnimationFrame(update);
		}
		return () => cancelAnimationFrame(frame);
	});

	function toggle(): void {
		if (!audio) return;
		if (audio.paused) void audio.play();
		else audio.pause();
	}
</script>

<div class="player">
	{#if url}
		<audio bind:this={audio} src={url} bind:paused onended={() => (playhead = null)}></audio>
		<button type="button" onclick={toggle} aria-label={paused ? 'Play the take' : 'Pause'}>
			<span aria-hidden="true">{paused ? '▶' : '❚❚'}</span>
			{seconds(sound.duration)}
		</button>
	{/if}
	<div class="tape">
		<Tape {sound} {live} {enough} {playhead} {heard} />
	</div>
</div>

<style>
	/* The button sits beside the tape, or above it on a narrow screen. */
	.player {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
	}

	.tape {
		flex: 1;
		min-width: min(100%, 20rem);
	}

	button {
		flex: none;
		white-space: nowrap;
	}
</style>
