<script lang="ts">
	import type { Model } from '#lib/api.ts';
	import { percent } from '#lib/format.ts';
	import { languageName } from '#lib/languages.ts';
	import { TRAINING_NAMES } from '#lib/modelFacts.ts';

	type Props = {
		models: Model[];
		selected: string; // the id of the model shown in detail
		onselect: (id: string) => void; // a click on a model's name shows its details
	};
	let { models, selected, onselect }: Props = $props();

	/** A share as a percentage, or a dash when the manifest doesn't give it. */
	function share(value: number | undefined): string {
		return value === undefined ? '–' : percent(value);
	}
</script>

<div class="scroll">
	<table>
		<thead>
			<tr>
				<th scope="col">Model</th>
				<th scope="col">Training</th>
				<th scope="col">Languages</th>
				<th scope="col" class="number">Emotions</th>
				<th scope="col" class="number">
					<abbr title="Unweighted average recall">UAR</abbr>
				</th>
				<th scope="col" class="number">Accuracy</th>
				<th scope="col" class="number">Macro-F1</th>
			</tr>
		</thead>
		<tbody>
			{#each models as model (model.id)}
				<tr class:selected={model.id === selected}>
					<th scope="row">
						<button
							aria-pressed={model.id === selected}
							onclick={() => onselect(model.id)}
						>
							{model.display_name}
						</button>
					</th>
					<td>{model.training ? TRAINING_NAMES[model.training] : '–'}</td>
					<td>{model.languages.map(languageName).join(', ')}</td>
					<td class="number">{model.labels.length}</td>
					<td class="number">{share(model.uar)}</td>
					<td class="number">{share(model.accuracy)}</td>
					<td class="number">{share(model.macro_f1)}</td>
				</tr>
			{/each}
		</tbody>
	</table>
</div>

<style>
	.scroll {
		overflow-x: auto; /* the table scrolls on its own on a narrow screen */
	}

	table {
		width: 100%;
		border-collapse: collapse;
		font-size: 0.9rem;
	}

	th,
	td {
		padding: 0.4rem 0.75rem 0.4rem 0;
		border-bottom: 1px solid var(--hairline);
		text-align: left;
		vertical-align: top;
	}

	thead th {
		font-weight: normal;
		font-size: 0.8rem;
		color: var(--text-secondary);
		border-bottom-color: var(--axis);
	}

	.number {
		text-align: right;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}

	th:last-child,
	td:last-child {
		padding-right: 0.5rem;
	}

	/* A model's name is an underlined link, since a click shows its details. */
	button {
		padding: 0;
		border: none;
		background: none;
		color: var(--accent);
		font: inherit;
		text-align: left;
		text-decoration: underline;
		text-underline-offset: 0.2em;
		cursor: pointer;
	}

	button:hover {
		text-decoration-thickness: 2px;
	}

	/* The model shown below: a bar at its row's left edge, and its name in plain bold. */
	.selected th:first-child {
		box-shadow: inset 3px 0 0 var(--accent);
	}

	.selected button {
		color: var(--text);
		font-weight: 600;
		text-decoration: none;
		cursor: default;
	}

	/* Room for the bar before each name, with the header lined up. */
	th:first-child {
		padding-left: 0.6rem;
	}

	abbr {
		text-decoration: none;
	}
</style>
