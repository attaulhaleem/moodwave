<script lang="ts">
	import type { Snippet } from 'svelte';

	let { href, children }: { href: string; children: Snippet } = $props();
</script>

<!-- Opens in a new tab; the arrow says so, and screen readers are told. -->
<a {href} target="_blank" rel="external noopener noreferrer">
	{@render children()}<span aria-hidden="true">↗</span><span class="visually-hidden">
		(opens in a new tab)
	</span>
</a>

<style>
	/* No margin before the arrow: a gap would break the link's underline. */
	span[aria-hidden] {
		font-size: 0.85em;
	}
</style>
