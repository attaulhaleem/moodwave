<script lang="ts">
	type Props = { disabled: boolean; onfile: (file: File) => void };
	let { disabled, onfile }: Props = $props();

	let dragging = $state(false);

	function hasFiles(event: DragEvent): boolean {
		return event.dataTransfer?.types.includes('Files') ?? false;
	}

	function ondragover(event: DragEvent): void {
		if (!hasFiles(event)) return;
		event.preventDefault(); // allows the drop
		dragging = !disabled;
	}

	function ondragleave(event: DragEvent): void {
		if (event.relatedTarget === null) dragging = false; // the file left the window
	}

	function ondrop(event: DragEvent): void {
		dragging = false;
		if (!hasFiles(event)) return;
		event.preventDefault(); // otherwise the browser leaves the page to open the file
		const file = event.dataTransfer?.files[0];
		if (file && !disabled) onfile(file);
	}
</script>

<!-- A file dropped anywhere on the page becomes the take. -->
<svelte:window {ondragover} {ondragleave} {ondrop} />

{#if dragging}
	<div class="drop" aria-hidden="true">Drop the file to analyse it</div>
{/if}

<style>
	.drop {
		position: fixed;
		inset: 1rem;
		z-index: 3; /* over the whole page, header included */
		display: grid;
		place-items: center;
		border: 2px solid var(--text-secondary);
		border-radius: 1rem;
		background: color-mix(in srgb, var(--surface) 90%, transparent);
		font-size: 1.25rem;
		pointer-events: none; /* the window still gets the drop */
	}
</style>
