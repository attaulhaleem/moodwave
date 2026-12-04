<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import '../app.css';
	import favicon from '#lib/assets/favicon.svg';
	import { REPO_URL } from '#lib/links.ts';
	import { loadModels } from '#lib/models.svelte.ts';
	import ServerStatus from '#lib/components/ServerStatus.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	/** 'page' on the link to the page being shown, so screen readers announce it. */
	function current(routeId: string): 'page' | undefined {
		return page.route.id === routeId ? 'page' : undefined;
	}

	// Every page asks, so the sleeping server starts waking up whichever page a visitor opens.
	onMount(() => {
		void loadModels();
	});
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<header>
	<a class="home" href={resolve('/')}>Voice Emotion Recognition</a>
	<nav>
		<a href={resolve('/evaluation')} aria-current={current('/evaluation')}>Evaluation</a>
		<a href={resolve('/how-it-works')} aria-current={current('/how-it-works')}>How it works</a>
		<a href={REPO_URL} rel="external">GitHub</a>
	</nav>
</header>

<ServerStatus />

<main>
	{@render children()}
</main>

<footer>
	<p>Recordings are analysed and never stored.</p>
</footer>

<style>
	header,
	main {
		width: 100%;
		max-width: var(--page-width);
		margin: 0 auto;
		padding-inline: 1.25rem;
	}

	header {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		align-items: baseline;
		gap: 0.5rem 1.5rem;
		padding-block: 1.25rem;
	}

	.home {
		color: var(--text);
		font-weight: 600;
		text-decoration: none;
	}

	nav {
		display: flex;
		gap: 1.25rem;
	}

	nav a {
		color: var(--text-secondary);
		text-decoration: none;
	}

	nav a:hover,
	nav a[aria-current='page'] {
		color: var(--text);
	}

	nav a[aria-current='page'] {
		text-decoration: underline;
		text-decoration-thickness: 2px;
		text-underline-offset: 0.4em;
	}

	main {
		flex: 1; /* keeps the footer at the bottom of a short page */
		padding-block: 1.5rem 4rem;
	}

	footer {
		padding: 1.5rem 1.25rem;
		border-top: 1px solid var(--hairline);
		font-size: 0.85rem;
		color: var(--text-secondary);
		text-align: center;
	}

	footer p {
		margin: 0;
	}
</style>
