<script lang="ts">
	import { onDestroy } from 'svelte';
	import EmotionBars from '#lib/charts/EmotionBars.svelte';
	import Details from '#lib/components/Details.svelte';
	import FileDrop from '#lib/components/FileDrop.svelte';
	import ModelSettings from '#lib/components/ModelSettings.svelte';
	import RecordButton from '#lib/components/RecordButton.svelte';
	import SentencePrompt from '#lib/components/SentencePrompt.svelte';
	import TakePlayer from '#lib/components/TakePlayer.svelte';
	import UploadButton from '#lib/components/UploadButton.svelte';
	import Verdict from '#lib/components/Verdict.svelte';
	import { heardWindows } from '#lib/inputs.ts';
	import { languagesOf, preferredLanguage } from '#lib/languages.ts';
	import { server } from '#lib/models.svelte.ts';
	import { session } from '#lib/session.svelte.ts';
	import { APP_NAME, APP_PURPOSE } from '#lib/site.ts';

	let models = $derived(server.models);
	// The models hear only this many seconds from the middle of a take.
	let speechSeconds = $derived(Math.max(...models.map((model) => model.features.duration_s)));
	let noModelChosen = $derived(session.modelIds.length === 0);
	// Every emotion the chosen models know, for the sentence to try.
	let emotions = $derived(
		models
			.filter((model) => session.modelIds.includes(model.id))
			.flatMap((model) => model.labels)
	);
	// A new take can start only between takes, and with a model to send it to.
	let canStart = $derived(
		!noModelChosen && (session.phase === 'ready' || session.phase === 'done')
	);
	let hasResults = $derived(session.phase === 'done' && session.predictions.length > 0);
	// The stretches of the take the models heard, marked on the tape.
	let heard = $derived(hasResults ? heardWindows(session.predictions) : []);
	// After a failed analysis, or a change of models, the same take can be analysed again.
	let canAnalyseAgain = $derived(
		session.phase === 'done' &&
			!noModelChosen &&
			(session.analysisFailed || session.modelsChanged)
	);

	// Start with the visitor's own language, once the models are known.
	$effect(() => {
		if (session.language === '' && models.length > 0) {
			const language = preferredLanguage(languagesOf(models), navigator.languages);
			session.chooseLanguage(language, models);
		}
	});

	// Leaving the page turns the microphone off.
	onDestroy(() => session.cancel());
</script>

<svelte:head>
	<title>{APP_NAME} · {APP_PURPOSE}</title>
</svelte:head>

<!-- Once there is a take, this section shrinks to a row, so the take and verdict fit below. -->
<section class="recorder" class:compact={session.take !== null} aria-label="Record">
	<h1>How do you sound?</h1>

	<!-- While the server is waking up, or can't be reached, the layout says so. -->
	{#if server.status === 'ready' && models.length === 0}
		<p>The server has no models loaded.</p>
	{:else if server.status === 'ready'}
		{#if !session.take}
			<div class="intro">
				<p>
					Say anything with feeling, and {APP_NAME} will guess the emotion in your voice.
				</p>
				<SentencePrompt language={session.language} {emotions} />
			</div>
		{/if}

		<div class="controls">
			<RecordButton
				phase={session.phase}
				sound={session.sound}
				again={session.take !== null}
				disabled={noModelChosen}
				onrecord={() => session.record()}
				onstop={() => session.stop()}
				oncancel={() => session.cancel()}
			/>
			<UploadButton disabled={!canStart} onfile={(file: File) => session.upload(file)} />
		</div>
		<FileDrop disabled={!canStart} onfile={(file: File) => session.upload(file)} />

		<div class="options">
			{#if session.error}
				<p class="error" role="alert">{session.error}</p>
			{/if}
			{#if session.warning}
				<p>{session.warning}</p>
			{/if}
			{#if !session.take}
				<p>Your voice is sent to the server, analysed and never stored.</p>
			{/if}
			<ModelSettings
				{models}
				language={session.language}
				bind:modelIds={session.modelIds}
				onlanguage={(language: string) => session.chooseLanguage(language, models)}
			/>
			{#if noModelChosen}
				<p class="error">Choose at least one model to record.</p>
			{/if}
		</div>
	{/if}
</section>

{#if session.sound}
	<section class="take" aria-label="Your take">
		<!-- Plays back exactly the file that was sent for analysis. -->
		<TakePlayer
			sound={session.sound}
			live={session.phase === 'recording'}
			enough={speechSeconds}
			url={session.take?.url ?? null}
			{heard}
		/>
		{#if canAnalyseAgain}
			<button class="again" onclick={() => session.analyse()}>Analyse again</button>
		{/if}
	</section>
{/if}

<section class="results" aria-label="Results">
	<!-- Read out by screen readers whenever it changes. -->
	<div aria-live="polite">
		{#if session.phase === 'analysing'}
			<p class="listening">Listening…</p>
		{:else if hasResults}
			<Verdict predictions={session.predictions} />
		{/if}
	</div>

	{#if hasResults}
		<EmotionBars predictions={session.predictions} {models} />
		{#if session.sound}
			<Details predictions={session.predictions} {models} sound={session.sound} />
		{/if}
	{/if}
</section>

<style>
	.recorder {
		--settings-align: center; /* for the model settings' rows */
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1.5rem;
		padding-top: 1.5rem;
		text-align: center;
	}

	.recorder h1 {
		margin: 0;
		font-size: clamp(2rem, 7vw, 2.5rem);
	}

	.intro {
		display: flex;
		flex-direction: column;
		gap: 1rem;
	}

	.intro p {
		margin: 0;
	}

	.controls {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1rem;
	}

	.options {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
		font-size: 0.9rem;
		color: var(--text-secondary);
	}

	.options p {
		margin: 0;
	}

	/* After a take: the title and controls side by side, wrapping on a narrow screen. */
	.compact {
		--settings-align: flex-start;
		flex-direction: row;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: 1rem 2rem;
		padding-top: 0;
		text-align: left;
	}

	.compact h1 {
		font-size: 1.75rem;
	}

	.compact .controls {
		flex-direction: row;
		flex-wrap: wrap;
		gap: 1rem 2rem;
	}

	.compact .options {
		flex-basis: 100%;
	}

	.take {
		margin-top: 1.5rem;
	}

	.again {
		margin-top: 0.75rem;
	}

	.results {
		margin-top: 2rem;
	}

	.listening {
		font-size: 1.25rem;
		color: var(--text-secondary);
	}
</style>
