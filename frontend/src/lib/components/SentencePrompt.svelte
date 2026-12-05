<script lang="ts">
	import { EMOTION_ADJECTIVES, EMOTION_EMOJI } from '#lib/emotions.ts';
	import { suggestionsFor } from '#lib/sentences.ts';

	type Props = {
		language: string; // the language the visitor will speak
		emotions: string[]; // the emotions the chosen models know
	};
	let { language, emotions }: Props = $props();

	let suggestions = $derived(suggestionsFor(language, emotions));
	let index = $state(0);
	// Wraps around, and stays in range when the list gets shorter.
	let suggestion = $derived(suggestions[index % suggestions.length]);
</script>

<!-- The button sits beside "Need an idea?", which never changes, so it stays put while the
     sentence below it changes. -->
<div class="prompt">
	<p class="hint">
		Need an idea?
		<button
			type="button"
			onclick={() => index++}
			aria-label="Another sentence"
			title="Another sentence"
		>
			<!-- A circular arrow: show another. -->
			<svg viewBox="0 0 24 24" aria-hidden="true">
				<path d="M20 12a8 8 0 1 1-2.34-5.66" />
				<path d="M20 4v5h-5" />
			</svg>
		</button>
	</p>
	<p class="hint">
		Try sounding {EMOTION_ADJECTIVES[suggestion.emotion] ?? suggestion.emotion}
		<span aria-hidden="true">{EMOTION_EMOJI[suggestion.emotion] ?? ''}</span>
	</p>
	<p class="sentence"><q>{suggestion.text}</q></p>
</div>

<style>
	.prompt {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.2rem;
	}

	p {
		margin: 0;
	}

	.hint {
		display: flex;
		align-items: center;
		gap: 0.4rem;
		color: var(--text-secondary);
	}

	.sentence {
		margin-top: 0.15rem;
		font-size: 1.15rem;
	}

	q {
		font-weight: 600;
	}

	button {
		display: grid;
		place-items: center;
		flex: none;
		width: 1.75rem;
		height: 1.75rem;
		padding: 0;
		border-color: var(--hairline);
		border-radius: 50%;
		color: var(--text-secondary);
	}

	button:hover {
		color: var(--text);
	}

	svg {
		width: 0.9rem;
		height: 0.9rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 2.2;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
</style>
