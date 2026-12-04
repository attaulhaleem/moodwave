<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		title: string;
		summary: string; // one line on what opening it shows
		open?: boolean;
		children: Snippet;
	};
	let { title, summary, open = $bindable(false), children }: Props = $props();
</script>

<!-- A section that opens on demand. Its content is drawn only while open, so closed ones cost
     nothing. -->
<details bind:open>
	<summary>
		<span>
			<span class="title">{title}</span>
			<span class="summary">{summary}</span>
		</span>
		<span class="chevron" aria-hidden="true"></span>
	</summary>
	{#if open}
		<div class="content">{@render children()}</div>
	{/if}
</details>

<style>
	details {
		border-bottom: 1px solid var(--hairline);
	}

	summary {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 1rem;
		padding: 1rem 0;
		list-style: none; /* the chevron replaces the triangle */
	}

	summary::-webkit-details-marker {
		display: none;
	}

	.title {
		display: block;
		font-size: 1.05rem;
		font-weight: 600;
	}

	.summary {
		display: block;
		font-size: 0.9rem;
		color: var(--text-secondary);
	}

	/* Points down when closed, up when open. */
	.chevron {
		flex: none;
		width: 0.55rem;
		height: 0.55rem;
		margin-right: 0.25rem;
		border-right: 2px solid var(--text-secondary);
		border-bottom: 2px solid var(--text-secondary);
		transform: translateY(-25%) rotate(45deg);
	}

	details[open] .chevron {
		transform: translateY(25%) rotate(-135deg);
	}

	summary:hover .chevron {
		border-color: var(--text);
	}

	.content {
		padding-bottom: 1.5rem;
	}
</style>
