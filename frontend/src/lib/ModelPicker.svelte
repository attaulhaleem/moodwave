<script lang="ts">
	import { onMount } from 'svelte';
	import type { Model } from '#lib/api.ts';

	type Props = { models: Model[]; selectedIds: string[] };
	let { models, selectedIds = $bindable() }: Props = $props();

	// Every language some model supports, e.g. ['en', 'de'], sorted by name.
	let languages = $derived(
		[...new Set(models.flatMap((model) => model.languages))].sort((a, b) =>
			languageName(a).localeCompare(languageName(b))
		)
	);
	let language = $state('');
	// A model trained on several languages is listed under each of them.
	let languageModels = $derived(models.filter((model) => model.languages.includes(language)));

	/** Switch to a language, with all of its models chosen. */
	function chooseLanguage(code: string): void {
		language = code;
		selectedIds = languageModels.map((model) => model.id);
	}

	/** The English name of a language code, e.g. 'German' for 'de'. */
	function languageName(code: string): string {
		try {
			return new Intl.DisplayNames(['en'], { type: 'language' }).of(code) ?? code;
		} catch {
			return code; // not a valid language code, so shown as it is
		}
	}

	// Start with the first language, before the page is first shown.
	onMount(() => chooseLanguage(languages[0]));
</script>

<fieldset>
	<legend>Language</legend>
	{#each languages as code (code)}
		<label>
			<input
				type="radio"
				name="language"
				checked={code === language}
				onchange={() => chooseLanguage(code)}
			/>
			{languageName(code)}
		</label>
	{/each}
</fieldset>

<fieldset>
	<legend>Models: {selectedIds.length} of {languageModels.length} chosen</legend>
	{#each languageModels as model (model.id)}
		<div>
			<label>
				<input type="checkbox" value={model.id} bind:group={selectedIds} />
				{model.display_name} · {model.arch} · {model.labels.length} emotions
				{#if model.uar !== undefined}
					· UAR {Math.round(model.uar * 100)} %
				{/if}
			</label>
		</div>
	{/each}
</fieldset>
