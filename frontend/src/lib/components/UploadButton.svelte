<script lang="ts">
	import { MAX_SECONDS } from '#lib/audio/microphone.ts';

	type Props = { disabled: boolean; onfile: (file: File) => void };
	let { disabled, onfile }: Props = $props();

	// The formats the server reads. Others the browser lists as audio are worth a try too.
	const ACCEPT = 'audio/*,.wav,.flac,.ogg,.mp3';

	function onchange(event: Event & { currentTarget: HTMLInputElement }): void {
		const file = event.currentTarget.files?.[0];
		event.currentTarget.value = ''; // so choosing the same file again still counts
		if (file) onfile(file);
	}
</script>

<p class="upload">
	<!-- The label is what shows; the file input inside it stays hidden but focusable. -->
	<label class:disabled>
		or upload a file
		<input class="visually-hidden" type="file" accept={ACCEPT} {disabled} {onchange} />
	</label>
	<small>WAV, FLAC, OGG or MP3, up to {MAX_SECONDS} s</small>
</p>

<style>
	.upload {
		margin: 0;
	}

	label {
		color: var(--accent);
		cursor: pointer;
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}

	label:focus-within {
		outline: 2px solid currentColor;
		outline-offset: 2px;
	}

	.disabled {
		cursor: not-allowed;
		opacity: 0.5;
	}

	small {
		display: block;
		color: var(--text-secondary);
	}
</style>
