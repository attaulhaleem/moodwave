<script lang="ts">
	import type { Model } from '#lib/api.ts';
	import { percent } from '#lib/format.ts';
	import { ALL_LANGUAGES, languageName, languagesOf, modelsFor } from '#lib/languages.ts';
	import { factsOf } from '#lib/modelFacts.ts';

	type Props = {
		models: Model[];
		language: string; // a language code, or ALL_LANGUAGES
		modelIds: string[]; // the chosen models
		onlanguage: (language: string) => void;
	};
	let { models, language, modelIds = $bindable(), onlanguage }: Props = $props();

	let languages = $derived(languagesOf(models));
	// "All languages" is only worth offering when there is more than one.
	let choices = $derived(languages.length > 1 ? [...languages, ALL_LANGUAGES] : languages);
	let shownModels = $derived(modelsFor(models, language));

	// e.g. "Listening with 3 English models", or "with 2 models" for all languages.
	let summary = $derived.by(() => {
		const n = modelIds.length;
		if (n === 0) return 'No model chosen';
		const which = language === ALL_LANGUAGES ? '' : `${languageName(language)} `;
		return `Listening with ${n} ${which}${n === 1 ? 'model' : 'models'}`;
	});

	/** A model's key facts and test score, e.g. "CNN · from scratch · 8 emotions · UAR 61 %". */
	function facts(model: Model): string {
		const uar = model.uar === undefined ? '' : ` · UAR ${percent(model.uar)}`;
		return factsOf(model) + uar;
	}
</script>

<details>
	<summary>{summary} · <span class="change">change</span></summary>

	<fieldset>
		<legend>Language you'll speak</legend>
		{#each choices as code (code)}
			<label>
				<input
					type="radio"
					name="language"
					checked={code === language}
					onchange={() => onlanguage(code)}
				/>
				{languageName(code)}
			</label>
		{/each}
	</fieldset>

	<fieldset>
		<legend>Models</legend>
		{#each shownModels as model (model.id)}
			<label>
				<input type="checkbox" value={model.id} bind:group={modelIds} />
				{model.display_name}
				<small>{facts(model)}</small>
			</label>
		{/each}
	</fieldset>
</details>

<style>
	/* Sized to its summary line; the open panel reads left to right whatever the page's alignment. */
	details {
		display: inline-block;
		max-width: 100%;
		text-align: left;
	}

	summary {
		list-style: none; /* "change" says it opens; no triangle needed */
	}

	summary::-webkit-details-marker {
		display: none;
	}

	.change {
		color: var(--accent);
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}

	fieldset {
		margin: 0.75rem 0 0;
		padding: 0.5rem 1rem 0.75rem;
		border: 1px solid var(--hairline);
		border-radius: 0.5rem;
		color: var(--text);
	}

	legend {
		padding: 0 0.25rem;
		font-size: 0.85rem;
		color: var(--text-secondary);
	}

	label {
		display: block;
		padding: 0.15rem 0;
	}

	small {
		display: block;
		margin-left: 1.6rem;
		color: var(--text-secondary);
	}
</style>
