<script lang="ts">
	import { percent } from '#lib/format.ts';

	type Props = {
		value: number; // the score, from 0 to 1
		chance: number; // what guessing would score, from 0 to 1
		colour: string; // the model's colour
	};
	let { value, chance, colour }: Props = $props();
</script>

<!-- A bar on a 0 to 100 % track, with a tick where guessing would land. -->
<div class="score" role="img" aria-label="{percent(value)}; guessing would get {percent(chance)}">
	<div class="track">
		<span class="bar" style:width="{value * 100}%" style:background={colour}></span>
		<span class="chance" style:left="{chance * 100}%"></span>
	</div>
	<span class="value">{percent(value)}</span>
</div>

<style>
	.score {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}

	.track {
		position: relative;
		flex: 1;
		height: 0.75rem;
		background: var(--hairline); /* the full 100 % */
		border-left: 1px solid var(--axis);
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
		width: 0;
		border-left: 2px dashed var(--text);
	}

	.value {
		min-width: 3rem;
		font-variant-numeric: tabular-nums;
	}
</style>
