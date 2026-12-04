<script lang="ts">
	import ExternalLink from '#lib/components/ExternalLink.svelte';
	import { TEAM } from '#lib/site.ts';

	/** What follows the name at index i, as in "Atta, Guo & Zhaofeng". */
	function after(i: number): string {
		if (i < TEAM.length - 2) return ', ';
		if (i === TEAM.length - 2) return ' & ';
		return '';
	}
</script>

<!-- The team's names; a name with a website links to it. -->
{#each TEAM as member, i (member.name)}
	{#if member.url}
		<ExternalLink href={member.url}>{member.name}</ExternalLink>
	{:else}
		{member.name}
	{/if}{after(i)}
{/each}
