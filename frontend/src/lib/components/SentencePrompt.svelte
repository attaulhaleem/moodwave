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

<div class="prompt">
	<p class="hint">
		Need an idea? Try sounding {EMOTION_ADJECTIVES[suggestion.emotion] ?? suggestion.emotion}
		<span aria-hidden="true">{EMOTION_EMOJI[suggestion.emotion] ?? ''}</span>
	</p>
	<p class="sentence">
		<q>{suggestion.text}</q>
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
</div>

<style>
	p {
		margin: 0;
	}

	.hint {
		color: var(--text-secondary);
	}

	.sentence {
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		font-size: 1.15rem;
	}

	q {
		font-weight: 600;
	}

	button {
		display: grid;
		place-items: center;
		flex: none;
		width: 2rem;
		height: 2rem;
		padding: 0;
		border-color: var(--hairline);
		border-radius: 50%;
		color: var(--text-secondary);
	}

	button:hover {
		color: var(--text);
	}

	svg {
		width: 1rem;
		height: 1rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 2.2;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
</style>
