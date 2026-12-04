<script lang="ts">
	import { loudnessContour, SILENCE_DB } from '#lib/analysis/loudness.ts';
	import { pitchContour } from '#lib/analysis/pitch.ts';
	import { HOP_SECONDS } from '#lib/analysis/spectrogram.ts';
	import { summarise } from '#lib/analysis/voice.ts';
	import type { Sound } from '#lib/audio/sound.ts';
	import LineChart from '#lib/charts/LineChart.svelte';
	import { EMOTION_CUES } from '#lib/emotions.ts';
	import { decibels, frequency, seconds } from '#lib/format.ts';

	type Props = {
		sound: Sound; // the take, decoded
		emotion: string; // the verdict, to compare with how it usually sounds
	};
	let { sound, emotion }: Props = $props();

	const PITCH = { low: 50, high: 450, ticks: [100, 200, 300, 400] };
	const LOUDNESS = { low: SILENCE_DB, high: 0, ticks: [-60, -40, -20, 0] };

	let samples = $derived(sound.samples.subarray(0, sound.length));
	let pitch = $derived(pitchContour(samples, sound.sampleRate));
	let loudness = $derived(loudnessContour(samples, sound.sampleRate));
	let summary = $derived(summarise(pitch, loudness, HOP_SECONDS));
	// The moment under the pointer, as an index into both contours.
	let pointer: number | null = $state(null);
</script>

<p>How your voice moved: pitch is how high it was, loudness how strong.</p>

<LineChart
	title="Pitch"
	values={pitch}
	step={HOP_SECONDS}
	duration={sound.duration}
	low={PITCH.low}
	high={PITCH.high}
	ticks={PITCH.ticks}
	format={frequency}
	bind:pointer
/>
<LineChart
	title="Loudness, below its loudest moment"
	values={loudness}
	step={HOP_SECONDS}
	duration={sound.duration}
	low={LOUDNESS.low}
	high={LOUDNESS.high}
	ticks={LOUDNESS.ticks}
	format={decibels}
	times
	bind:pointer
/>

<p class="readout" aria-hidden="true">
	{#if pointer !== null}
		<!-- The pitch contour ends a little earlier than the loudness one. -->
		{@const hz = pitch[pointer] ?? null}
		{seconds(pointer * HOP_SECONDS)} · {hz === null ? 'no voice' : frequency(hz)} ·
		{decibels(loudness[pointer])}
	{:else}
		Point at a chart to read the pitch and loudness at that moment.
	{/if}
</p>

<dl class="summary">
	<div>
		<dt>Typical pitch</dt>
		<dd>{summary.medianPitch ? frequency(summary.medianPitch) : '–'}</dd>
	</div>
	<div>
		<dt>Pitch range</dt>
		<dd>
			{#if summary.pitchRange}
				{frequency(summary.pitchRange.low)}–{frequency(summary.pitchRange.high)}
				<small>{Math.round(summary.pitchRange.semitones)} semitones</small>
			{:else}
				–
			{/if}
		</dd>
	</div>
	<div>
		<dt>Speaking time</dt>
		<dd>{seconds(summary.speakingSeconds)}</dd>
	</div>
</dl>

{#if EMOTION_CUES[emotion]}
	<p class="cue">
		<span class="emotion">{emotion}</span> tends to sound {EMOTION_CUES[emotion]}.
	</p>
{/if}

<style>
	.readout {
		font-size: 0.85rem;
		color: var(--text-secondary);
		font-variant-numeric: tabular-nums;
	}

	.summary {
		display: flex;
		flex-wrap: wrap;
		gap: 1rem 2.5rem;
		margin: 1rem 0;
	}

	dt {
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	dd {
		margin: 0;
		font-size: 1.25rem;
		font-weight: 600;
	}

	small {
		display: block;
		font-size: 0.8rem;
		font-weight: normal;
		color: var(--text-secondary);
	}

	.emotion {
		text-transform: capitalize;
	}
</style>
