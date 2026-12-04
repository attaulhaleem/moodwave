<script lang="ts">
	import { onDestroy } from 'svelte';
	import FileDrop from '#lib/components/FileDrop.svelte';
	import ModelSettings from '#lib/components/ModelSettings.svelte';
	import RecordButton from '#lib/components/RecordButton.svelte';
	import DotPlot from '#lib/charts/DotPlot.svelte';
	import SentencePrompt from '#lib/components/SentencePrompt.svelte';
	import TakePlayer from '#lib/components/TakePlayer.svelte';
	import Spectrogram from '#lib/components/Spectrogram.svelte';
	import UploadButton from '#lib/components/UploadButton.svelte';
	import Verdict from '#lib/components/Verdict.svelte';
	import { languagesOf, preferredLanguage } from '#lib/languages.ts';
	import { server } from '#lib/models.svelte.ts';
	import { session } from '#lib/session.svelte.ts';

	let models = $derived(server.models);
	// The models hear only this many seconds from the middle of a take.
	let speechSeconds = $derived(Math.max(...models.map((model) => model.features.duration_s)));
	let noModelChosen = $derived(session.modelIds.length === 0);
	// A new take can start only between takes, and with a model to send it to.
	let canStart = $derived(
		!noModelChosen && (session.phase === 'ready' || session.phase === 'done')
	);
	let hasResults = $derived(session.phase === 'done' && session.predictions.length > 0);
	// After a failed analysis, or a change of models, the same take can be analysed again.
	let canAnalyseAgain = $derived(
		session.phase === 'done' && (session.error !== '' || session.modelsChanged)
	);

	// Start with the visitor's own language, once the models are known.
	$effect(() => {
		if (session.language === '' && models.length > 0) {
			const language = preferredLanguage(languagesOf(models), navigator.languages);
			session.chooseLanguage(language, models);
		}
	});

	// Leaving the page turns the microphone off.
	onDestroy(() => void session.cancel());
</script>

<svelte:head>
	<title>Voice Emotion Recognition</title>
</svelte:head>

<section aria-label="Record">
	<h1>How do you sound?</h1>

	<!-- While the server is waking up, or can't be reached, the layout says so. -->
	{#if server.status === 'ready' && models.length === 0}
		<p>The server has no models loaded.</p>
	{:else if server.status === 'ready'}
		<!-- Once there is a take, the intro makes way for it. -->
		{#if !session.take}
			<p>Say one short sentence with feeling, about {speechSeconds} seconds.</p>
			<SentencePrompt language={session.language} />
		{/if}

		<RecordButton
			phase={session.phase}
			sound={session.sound}
			again={session.take !== null}
			disabled={noModelChosen}
			onrecord={() => session.record()}
			onstop={() => session.stop()}
		/>
		<UploadButton disabled={!canStart} onfile={(file: File) => session.upload(file)} />
		<FileDrop disabled={!canStart} onfile={(file: File) => session.upload(file)} />

		{#if session.error}
			<p role="alert">{session.error}</p>
		{/if}
		{#if session.warning}
			<p>{session.warning}</p>
		{/if}
		<p>Your voice is sent to the server, analysed and never stored.</p>

		<ModelSettings
			{models}
			language={session.language}
			bind:modelIds={session.modelIds}
			onlanguage={(language: string) => session.chooseLanguage(language, models)}
		/>
		{#if noModelChosen}
			<p>Choose at least one model to record.</p>
		{/if}
	{/if}
</section>

{#if session.sound}
	<section aria-label="Your take">
		<!-- Plays back exactly the file that was sent for analysis. -->
		<TakePlayer
			sound={session.sound}
			live={session.phase === 'recording'}
			enough={speechSeconds}
			url={session.take?.url ?? null}
		/>
		{#if canAnalyseAgain}
			<button onclick={() => session.analyse()}>Analyse again</button>
		{/if}
	</section>
{/if}

<section aria-label="Results">
	<!-- Read out by screen readers whenever it changes. -->
	<div aria-live="polite">
		{#if session.phase === 'analysing'}
			<p>Listening…</p>
		{:else if hasResults}
			<Verdict predictions={session.predictions} />
		{/if}
	</div>

	{#if hasResults}
		<DotPlot predictions={session.predictions} {models} />
		<figure>
			<Spectrogram spectrogram={session.predictions[0].spectrogram} />
			<figcaption>
				What the models heard: up to {speechSeconds} seconds from the middle of your take, once
				the silence at both ends is trimmed.
			</figcaption>
		</figure>
	{/if}
</section>
