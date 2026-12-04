<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import '../app.css';
	import favicon from '#lib/assets/favicon.svg';
	import { loadModels } from '#lib/models.svelte.ts';
	import ServerStatus from '#lib/components/ServerStatus.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const REPO_URL = 'https://github.com/attaulhaleem/voice-emotion-recognition';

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
	<a href={resolve('/')}>Voice Emotion Recognition</a>
	<nav>
		<a href={resolve('/evaluation')} aria-current={current('/evaluation')}>Evaluation</a>
		<a href={resolve('/how-it-works')} aria-current={current('/how-it-works')}>How it works</a>
		<a href={REPO_URL}>GitHub</a>
	</nav>
</header>

<ServerStatus />

<main>
	{@render children()}
</main>

<footer>
	<p>Recordings are analysed and never stored.</p>
</footer>
