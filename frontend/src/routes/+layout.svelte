<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import '../app.css';
	import logo from '#lib/assets/logo.svg';
	import ExternalLink from '#lib/components/ExternalLink.svelte';
	import GitHubMark from '#lib/components/GitHubMark.svelte';
	import ServerStatus from '#lib/components/ServerStatus.svelte';
	import Team from '#lib/components/Team.svelte';
	import { loadModels } from '#lib/models.svelte.ts';
	import { APP_DESCRIPTION, APP_NAME, REPO_URL, YEAR } from '#lib/site.ts';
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
	<link rel="icon" href={logo} />
	<meta name="description" content={APP_DESCRIPTION} />
</svelte:head>

<!-- The header and footer are the same bar: a name on the left, links on the right.
     The header stays at the top while the page scrolls. -->
<header>
	<div class="bar">
		<a class="home" href={resolve('/')}>
			<img src={logo} alt="" width="28" height="28" />
			{APP_NAME}
		</a>
		<nav>
			<a href={resolve('/')} aria-current={current('/')}>Demo</a>
			<a href={resolve('/evaluation')} aria-current={current('/evaluation')}>Evaluation</a>
			<a href={resolve('/about')} aria-current={current('/about')}>About</a>
			<ExternalLink href={REPO_URL}><GitHubMark />GitHub</ExternalLink>
		</nav>
	</div>
</header>

<ServerStatus />

<main>
	{@render children()}
</main>

<footer>
	<div class="bar">
		<span>Made by <Team /> · {YEAR}</span>
		<a class="top" href="#top">Back to top <span aria-hidden="true">↑</span></a>
	</div>
</footer>

<style>
	header {
		position: sticky;
		top: 0;
		z-index: 2; /* above chart tooltips */
		border-bottom: 1px solid var(--hairline);
		background: var(--surface);
	}

	footer {
		border-top: 1px solid var(--hairline);
	}

	.bar,
	main {
		width: 100%;
		max-width: var(--page-width);
		margin: 0 auto;
		padding-inline: 1.25rem;
	}

	.bar {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		align-items: center;
		gap: 0.5rem 1.5rem;
		padding-block: clamp(0.75rem, 2.5vw, 1.25rem); /* thinner on phones, where it wraps */
		font-size: 0.95rem;
		color: var(--text-secondary);
	}

	/* The name beside the logo: the app's wordmark. */
	.home {
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		color: var(--text);
		font-size: 1.15rem;
		font-weight: 700;
		letter-spacing: -0.02em;
		text-decoration: none;
	}

	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem clamp(0.75rem, 3vw, 1.25rem); /* closer on phones, to fit on one line */
	}

	/* :global reaches the link inside ExternalLink too. */
	nav :global(a) {
		color: var(--text-secondary);
		text-decoration: none;
	}

	nav :global(a:hover),
	nav a[aria-current='page'] {
		color: var(--text);
	}

	/* A link in the footer's note keeps its underline but not the accent colour. */
	footer :global(a) {
		color: inherit;
	}

	footer :global(a:hover) {
		color: var(--text);
	}

	/* Back to top stands alone, so it looks like the header's links. */
	footer .top {
		text-decoration: none;
	}

	nav a[aria-current='page'] {
		text-decoration: underline;
		text-decoration-thickness: 2px;
		text-underline-offset: 0.4em;
	}

	main {
		flex: 1; /* keeps the footer at the bottom of a short page */
		padding-block: 2rem 4rem;
	}
</style>
