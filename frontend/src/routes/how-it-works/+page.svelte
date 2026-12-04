<script lang="ts">
	import { resolve } from '$app/paths';
	import type { Model } from '#lib/api.ts';
	import Marker from '#lib/charts/Marker.svelte';
	import { EMOTION_CUES } from '#lib/emotions.ts';
	import ExternalLink from '#lib/components/ExternalLink.svelte';
	import { factsOf } from '#lib/modelFacts.ts';
	import { server, styleOf } from '#lib/models.svelte.ts';
	import { README_URL, REPO_URL, TEAM, YEAR } from '#lib/site.ts';

	// From the voice to the verdict: a short name for the figure, and what happens.
	const STEPS = [
		{ name: 'Your voice', text: 'Up to 10 s, from the microphone or a file.' },
		{
			name: '16 kHz mono',
			text: 'Mixed to one channel and resampled to 16,000 samples a second.'
		},
		{
			name: 'Middle 3 s',
			text: 'Silence at both ends is trimmed and the volume evened out; then the middle 3 s are kept, or short takes padded with silence.'
		},
		{
			name: '64 × 301',
			text: 'A log-mel spectrogram: 64 pitch bands, spaced the way we hear, every 10 ms, in decibels, standardised like the training data.'
		},
		{
			name: 'CNN',
			text: 'Each model reads the spectrogram like a picture and gives a probability for every emotion it knows.'
		},
		{ name: 'Verdict', text: 'The emotion most models put first.' }
	];

	// How each kind of training is explained, in the order shown.
	const TRAINING = [
		{
			kind: 'scratch',
			title: 'Trained from scratch',
			text: 'A small network that learns everything from the emotional speech itself.'
		},
		{
			kind: 'transfer',
			title: 'Transfer learning',
			text: 'A network first trained on millions of photos, then taught to read spectrograms of emotional speech.'
		},
		{ kind: undefined, title: 'Other models', text: '' }
	];

	// The kinds of training the server's models use, each with its models.
	let kinds = $derived(
		TRAINING.map((kind) => ({
			...kind,
			models: server.models.filter((model: Model) => model.training === kind.kind)
		})).filter((kind) => kind.models.length > 0)
	);
</script>

<svelte:head>
	<title>How it works · Voice Emotion Recognition</title>
</svelte:head>

<h1>How it works</h1>
<p>From your voice to an emotion, step by step.</p>

<section aria-labelledby="pipeline">
	<h2 id="pipeline">From voice to verdict</h2>
	<ol class="flow" aria-hidden="true">
		{#each STEPS as step (step.name)}
			<li><span>{step.name}</span></li>
		{/each}
	</ol>
	<ol class="steps">
		{#each STEPS as step (step.name)}
			<li><strong>{step.name}.</strong> {step.text}</li>
		{/each}
	</ol>
	<p class="note">
		The tape and the pitch and loudness charts are drawn in your browser, for you to look at.
		The spectrogram under Look closer is exactly what the models saw.
	</p>
</section>

<section aria-labelledby="models">
	<h2 id="models">The models</h2>
	{#each kinds as kind (kind.title)}
		<h3>{kind.title}</h3>
		{#if kind.text}<p>{kind.text}</p>{/if}
		<ul class="models">
			{#each kind.models as model (model.id)}
				<li>
					<Marker style={styleOf(model.id)} />
					{model.display_name}
					<small>{factsOf(model)}</small>
				</li>
			{/each}
		</ul>
	{:else}
		<p class="note">The models appear here once the server answers.</p>
	{/each}
</section>

<section aria-labelledby="testing">
	<h2 id="testing">Honest testing</h2>
	<ul>
		<li>
			No speaker is in both the training and the test data, so the scores say how a model does
			with a voice it has never heard, like yours.
		</li>
		<li>
			Corpora with fewer than 30 speakers are tested by leave-speakers-out cross-validation:
			each round holds a few speakers back, and every speaker is held back once.
		</li>
		<li>
			The main score is UAR, the average of each emotion's hit rate, set against what guessing
			would get. <a href={resolve('/evaluation')}>See the results</a>
		</li>
	</ul>
</section>

<section aria-labelledby="cues">
	<h2 id="cues">How emotions tend to sound</h2>
	<p>
		Typical cues in acted speech. Real voices vary a lot, from person to person and moment to
		moment.
	</p>
	<table>
		<thead>
			<tr><th scope="col">Emotion</th><th scope="col">Tends to sound</th></tr>
		</thead>
		<tbody>
			{#each Object.entries(EMOTION_CUES) as [emotion, cue] (emotion)}
				<tr><th scope="row">{emotion}</th><td>{cue}</td></tr>
			{/each}
		</tbody>
	</table>
</section>

<section aria-labelledby="privacy">
	<h2 id="privacy">Privacy and fair use</h2>
	<ul>
		<li>Your recording is sent to the server, analysed in memory and never stored.</li>
		<li>Ask before you record someone else.</li>
		<li>
			The models guess from short, acted clips. Don't use them to judge how a real person
			feels, and never to make decisions about people.
		</li>
	</ul>
</section>

<section aria-labelledby="limits">
	<h2 id="limits">Limits</h2>
	<ul>
		<li>The models learned from actors; everyday speech is usually subtler.</li>
		<li>
			Microphones, rooms, background noise and the browser's noise suppression change the
			sound.
		</li>
		<li>Each model knows only the emotions and languages it was trained on.</li>
		<li>Only 3 s are analysed: the middle of what you said.</li>
		<li>The free server sleeps when nobody uses it, so the first visit can take a minute.</li>
	</ul>
</section>

<section aria-labelledby="team">
	<h2 id="team">The team</h2>
	<p>
		A student project on speech emotion recognition, made by {TEAM} in {YEAR}. The method, the
		full results and who did what are in the <ExternalLink href={README_URL}>
			README
		</ExternalLink>; the code is on <ExternalLink href={REPO_URL}>GitHub</ExternalLink>.
	</p>
</section>

<style>
	.flow {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
		padding: 0;
		list-style: none;
	}

	.flow span {
		display: inline-block;
		padding: 0.35rem 0.75rem;
		border: 1px solid var(--axis);
		border-radius: 999px;
		font-size: 0.9rem;
	}

	/* An arrow before every step but the first. */
	.flow li + li::before {
		content: '→';
		margin-right: 0.5rem;
		color: var(--text-secondary);
	}

	.note {
		font-size: 0.9rem;
		color: var(--text-secondary);
	}

	.models {
		padding: 0;
		list-style: none;
	}

	.models li {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0 0.5rem;
		margin: 0.35rem 0;
	}

	small {
		color: var(--text-secondary);
	}

	table {
		border-collapse: collapse;
	}

	th,
	td {
		padding: 0.4rem 1rem 0.4rem 0;
		border-bottom: 1px solid var(--hairline);
		text-align: left;
		vertical-align: top;
	}

	thead th {
		font-weight: normal;
		font-size: 0.8rem;
		color: var(--text-secondary);
		border-bottom-color: var(--axis);
	}

	tbody th {
		font-weight: normal;
		text-transform: capitalize;
	}
</style>
