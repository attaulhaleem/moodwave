<script lang="ts">
	import type { Snippet } from 'svelte';

	type Tab = { id: string; label: string };
	type Props = {
		label: string; // what the tabs are for, for screen readers
		tabs: Tab[];
		selected: string; // the id of the tab shown
		panel: Snippet<[string]>; // draws the panel for a tab id
	};
	let { label, tabs, selected = $bindable(), panel }: Props = $props();

	const id = $props.id(); // unique on the page, to link each tab to its panel

	/** The arrow keys, Home and End move between tabs, as screen reader users expect. */
	function onkeydown(event: KeyboardEvent): void {
		const current = tabs.findIndex((tab) => tab.id === selected);
		const moves: Record<string, number> = {
			ArrowRight: (current + 1) % tabs.length,
			ArrowLeft: (current - 1 + tabs.length) % tabs.length,
			Home: 0,
			End: tabs.length - 1
		};
		if (!(event.key in moves)) return;
		event.preventDefault();
		selected = tabs[moves[event.key]].id;
		document.getElementById(`${id}-${selected}`)?.focus();
	}
</script>

<div class="tabs" role="tablist" aria-label={label}>
	{#each tabs as tab (tab.id)}
		<button
			type="button"
			role="tab"
			id="{id}-{tab.id}"
			aria-selected={tab.id === selected}
			aria-controls="{id}-panel"
			tabindex={tab.id === selected ? 0 : -1}
			onclick={() => (selected = tab.id)}
			{onkeydown}
		>
			{tab.label}
		</button>
	{/each}
</div>

<div class="panel" role="tabpanel" id="{id}-panel" aria-labelledby="{id}-{selected}">
	{@render panel(selected)}
</div>

<style>
	.tabs {
		display: flex;
		gap: 0.25rem;
		border-bottom: 1px solid var(--hairline);
	}

	button {
		padding: 0.5rem 0.75rem;
		border: none;
		border-bottom: 2px solid transparent;
		border-radius: 0;
		background: none;
		color: var(--text-secondary);
		font: inherit;
		cursor: pointer;
	}

	button[aria-selected='true'] {
		border-bottom-color: var(--text);
		color: var(--text);
	}

	.panel {
		padding-top: 1rem;
	}
</style>
