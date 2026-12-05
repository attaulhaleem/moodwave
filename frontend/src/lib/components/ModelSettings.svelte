<script lang="ts">
	import type { Model } from '#lib/api.ts';
	import Marker from '#lib/charts/Marker.svelte';
	import { percent } from '#lib/format.ts';
	import { ALL_LANGUAGES, languageName, languagesOf, modelsFor } from '#lib/languages.ts';
	import { factsOf } from '#lib/modelFacts.ts';
	import { styleOf } from '#lib/models.svelte.ts';

	type Props = {
		models: Model[];
		language: string; // a language code, or ALL_LANGUAGES
		modelIds: string[]; // the chosen models
		onlanguage: (language: string) => void;
	};
	let { models, language, modelIds = $bindable(), onlanguage }: Props = $props();

	const id = $props.id(); // unique on the page, to name the radio group and its label

	let languages = $derived(languagesOf(models));
	// "All languages" is only worth offering when there is more than one.
	let choices = $derived(languages.length > 1 ? [...languages, ALL_LANGUAGES] : languages);
	let shownModels = $derived(modelsFor(models, language));

	/** A model's key facts and test score, e.g. "CNN · from scratch · 8 emotions · UAR 61 %". */
	function facts(model: Model): string {
		const uar = model.uar === undefined ? '' : ` · UAR ${percent(model.uar)}`;
		return factsOf(model) + uar;
	}
</script>

<!-- The rows line up as the page asks with --settings-align: centred before a take, say. -->
<div class="settings">
	<div class="row" role="radiogroup" aria-labelledby="{id}-language">
		<span class="name" id="{id}-language">Language</span>
		{#each choices as code (code)}
			<label class="pill">
				<input
					class="visually-hidden"
					type="radio"
					name="{id}-language"
					checked={code === language}
					onchange={() => onlanguage(code)}
				/>
				{languageName(code)}
			</label>
		{/each}
	</div>

	<div class="row" role="group" aria-labelledby="{id}-models">
		<span class="name" id="{id}-models">Models</span>
		{#each shownModels as model (model.id)}
			<!-- The facts show on hover, and screen readers read them as a description. -->
			<label class="pill" title={facts(model)}>
				<input
					class="visually-hidden"
					type="checkbox"
					value={model.id}
					bind:group={modelIds}
				/>
				<Marker style={styleOf(model.id)} />
				{model.display_name}
			</label>
		{/each}
	</div>
</div>

<style>
	.settings {
		display: flex;
		flex-direction: column;
		gap: 0.6rem;
		font-size: 0.85rem;
	}

	.row {
		display: flex;
		flex-wrap: wrap;
		justify-content: var(--settings-align, flex-start);
		align-items: center;
		gap: 0.4rem;
	}

	.name {
		margin-right: 0.35rem;
		color: var(--text-secondary);
	}

	/* Each choice is a toggle: the radio button or checkbox inside is hidden. */
	.pill {
		position: relative; /* keeps the hidden input in place */
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		padding: 0.15rem 0.7rem;
		border: 1px solid var(--hairline);
		border-radius: 999px;
		color: var(--text-secondary);
		cursor: pointer;
	}

	.pill:hover {
		border-color: var(--axis);
	}

	/* Chosen: dark outline and text. */
	.pill:has(input:checked) {
		border-color: var(--text);
		color: var(--text);
	}

	/* A model left out keeps its marker, faded like its name. */
	.pill:not(:has(input:checked)) :global(svg) {
		opacity: 0.4;
	}

	.pill:has(input:focus-visible) {
		outline: 2px solid var(--accent);
		outline-offset: 2px;
	}
</style>
