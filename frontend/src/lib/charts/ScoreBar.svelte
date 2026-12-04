<script lang="ts">
	type Props = {
		value: number; // the score, from 0 to 1
		chance: number; // what guessing would score, from 0 to 1
		colour: string; // the model's colour
	};
	let { value, chance, colour }: Props = $props();
</script>

<!-- A bar on a 0 to 100 % track, with a dashed tick where guessing would land. The numbers are
     written next to it, so it is hidden from screen readers. -->
<div class="track" aria-hidden="true">
	<span class="bar" style:width="{value * 100}%" style:background={colour}></span>
	<span class="chance" style:left="{chance * 100}%"></span>
</div>

<style>
	.track {
		position: relative;
		height: 0.75rem;
		background: var(--hairline); /* the full 100 % */
	}

	.bar {
		position: absolute;
		top: 0;
		bottom: 0;
		left: 0;
		border-radius: 0 4px 4px 0; /* round at the data end only */
	}

	.chance {
		position: absolute;
		top: -0.25rem;
		bottom: -0.25rem;
		border-left: 2px dashed var(--text);
	}
</style>
