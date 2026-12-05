/**
 * Whether a block from the microphone is pure digital silence: every sample exactly 0.
 *
 * A real microphone always picks up a little noise, so it never sends that. The browser does,
 * when its audio thread runs short of microphone sound for a moment: it fills the block with
 * zeros. Kept, those blocks would cut a silent hole into the middle of what was said.
 */
export function isDropout(block: Float32Array[]): boolean {
	return block.every((samples) => samples.every((sample) => sample === 0));
}
