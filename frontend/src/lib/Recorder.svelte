<script lang="ts">
	import { MAX_SECONDS, startRecording, type Recording } from '#lib/microphone.ts';

	type Props = { onrecorded: (wav: Blob) => void; disabled?: boolean };
	let { onrecorded, disabled = false }: Props = $props();

	let recording: Recording | null = null;
	let status: 'idle' | 'starting' | 'recording' = $state('idle');
	let seconds = $state(0);
	let warning = $state('');
	let errorMessage = $state('');

	async function start(): Promise<void> {
		status = 'starting'; // the browser may be asking for permission
		errorMessage = '';
		seconds = 0;
		try {
			recording = await startRecording((recorded) => {
				seconds = recorded;
				if (recorded >= MAX_SECONDS) void stop();
			});
		} catch (error) {
			errorMessage = error instanceof Error ? error.message : String(error);
			status = 'idle';
			return;
		}
		status = 'recording';

		const leftOn = recording.processingLeftOn;
		warning =
			leftOn.length > 0
				? `This browser kept its ${leftOn.join(', ')} on, which can make the results less reliable.`
				: '';
	}

	async function stop(): Promise<void> {
		if (!recording) return; // already stopped: by the button or by reaching the limit
		const finished = recording;
		recording = null;
		status = 'idle';
		try {
			onrecorded(await finished.stop());
		} catch (error) {
			errorMessage = error instanceof Error ? error.message : String(error);
		}
	}
</script>

<p>Your recording is sent to the server for analysis and isn't kept.</p>

{#if status === 'recording'}
	<button onclick={stop}>Stop ({Math.floor(seconds)} / {MAX_SECONDS} s)</button>
{:else}
	<button onclick={start} disabled={disabled || status === 'starting'}>Record</button>
{/if}

{#if warning}
	<p>{warning}</p>
{/if}
{#if errorMessage}
	<p>{errorMessage}</p>
{/if}
