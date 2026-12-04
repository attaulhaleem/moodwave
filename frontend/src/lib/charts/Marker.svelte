<script lang="ts">
	import type { ModelStyle } from '#lib/models.svelte.ts';

	let { style, size = 12 }: { style: ModelStyle; size?: number } = $props();

	// Each shape in a 12 × 12 box, its centre at (6, 6).
	const PATHS = {
		circle: 'M6 1a5 5 0 1 1 0 10a5 5 0 1 1 0-10z',
		square: 'M1.5 1.5h9v9h-9z',
		diamond: 'M6 0.5l5.5 5.5l-5.5 5.5l-5.5-5.5z',
		triangle: 'M6 1l5.5 10h-11z'
	};
</script>

<!-- The surface-coloured outline keeps overlapping markers apart. -->
<svg width={size} height={size} viewBox="-1 -1 14 14" aria-hidden="true">
	<path d={PATHS[style.shape]} fill={style.colour} stroke="var(--surface)" stroke-width="2" />
</svg>

<style>
	svg {
		display: block;
		overflow: visible;
	}

	path {
		paint-order: stroke;
	}
</style>
