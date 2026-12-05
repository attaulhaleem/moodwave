import { mixToMono, Sound } from './sound.ts';

/** The rate takes are decoded at for showing them: the models' own, enough for 0 to 8 kHz. */
const DECODE_RATE = 16_000;

/** Decode an audio file into mono sound. Rejects if the browser can't read it as audio. */
export async function decodeAudio(file: Blob): Promise<Sound> {
	// An offline context only works out audio: it never plays it or asks for the speakers.
	const context = new OfflineAudioContext(1, 1, DECODE_RATE);
	const buffer = await context.decodeAudioData(await file.arrayBuffer());
	const channels = Array.from({ length: buffer.numberOfChannels }, (_, i) =>
		buffer.getChannelData(i)
	);
	return new Sound(DECODE_RATE, mixToMono(channels));
}
