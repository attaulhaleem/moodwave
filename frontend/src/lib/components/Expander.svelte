<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		title: string;
		summary: string; // one line on what it shows
		open?: boolean; // open to start with, unless set to false
		children: Snippet;
	};
	let { title, summary, open = $bindable(true), children }: Props = $props();
</script>

<!-- A section the visitor can close and open again. Its content is drawn only while open, so
     closed ones cost nothing. -->
<details bind:open>
	<summary>
		<span>
			<span class="title">{title}</span>
			<span class="summary">{summary}</span>
		</span>
		<span class="toggle" aria-hidden="true"><span class="chevron"></span></span>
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
		cursor: pointer;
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

	/* A round button like the app's others, so the row reads as something to click. */
	.toggle {
		display: grid;
		place-items: center;
		flex: none;
		width: 1.75rem;
		height: 1.75rem;
		border: 1px solid var(--hairline);
		border-radius: 50%;
	}

	summary:hover .toggle {
		border-color: var(--axis);
	}

	/* Points down when closed, up when open. */
	.chevron {
		width: 0.45rem;
		height: 0.45rem;
		border-right: 2px solid var(--text-secondary);
		border-bottom: 2px solid var(--text-secondary);
		transform: translateY(-20%) rotate(45deg);
	}

	details[open] .chevron {
		transform: translateY(20%) rotate(-135deg);
	}

	summary:hover .chevron {
		border-color: var(--text);
	}

	.content {
		padding-bottom: 1.5rem;
	}
</style>
