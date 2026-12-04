const HEADER_BYTES = 44;
const BYTES_PER_SAMPLE = 2; // 16-bit, like the training corpora

/**
 * Make a 16-bit WAV file from raw samples: one array per channel, all the same length.
 * The audio is kept as recorded: the backend mixes it to mono and resamples it, as in training.
 */
export function encodeWav(channels: Float32Array[], sampleRate: number): Blob {
	const channelCount = channels.length;
	const frameCount = channels[0].length;
	const dataBytes = frameCount * channelCount * BYTES_PER_SAMPLE;
	const view = new DataView(new ArrayBuffer(HEADER_BYTES + dataBytes));

	// The file starts with "RIFF", the size of what follows, and "WAVE".
	writeText(view, 0, 'RIFF');
	view.setUint32(4, HEADER_BYTES - 8 + dataBytes, true);
	writeText(view, 8, 'WAVE');

	// The "fmt " chunk says how the samples are stored.
	writeText(view, 12, 'fmt ');
	view.setUint32(16, 16, true); // size of the rest of this chunk
	view.setUint16(20, 1, true); // 1 = uncompressed PCM
	view.setUint16(22, channelCount, true);
	view.setUint32(24, sampleRate, true);
	view.setUint32(28, sampleRate * channelCount * BYTES_PER_SAMPLE, true); // bytes per second
	view.setUint16(32, channelCount * BYTES_PER_SAMPLE, true); // bytes per frame
	view.setUint16(34, BYTES_PER_SAMPLE * 8, true); // bits per sample

	// The "data" chunk holds the samples, one frame at a time: channel 1, channel 2, ...
	writeText(view, 36, 'data');
	view.setUint32(40, dataBytes, true);

	let offset = HEADER_BYTES;
	for (let frame = 0; frame < frameCount; frame++) {
		for (const channel of channels) {
			view.setInt16(offset, toInt16(channel[frame]), true);
			offset += BYTES_PER_SAMPLE;
		}
	}

	return new Blob([view.buffer], { type: 'audio/wav' });
}

/** Turn a sample from -1..1 into a 16-bit integer, clipping anything louder. */
function toInt16(sample: number): number {
	const clipped = Math.max(-1, Math.min(1, sample));
	return Math.round(clipped * 32767);
}

/** Write ASCII text, such as a chunk name, into the file at offset. */
function writeText(view: DataView, offset: number, text: string): void {
	for (let i = 0; i < text.length; i++) {
		view.setUint8(offset + i, text.charCodeAt(i));
	}
}
