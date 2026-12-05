import { describe, expect, it } from 'vitest';
import { heardWindows, inputGroups } from '#lib/inputs.ts';
import { FEATURES, makeModel, makePrediction } from '#lib/testData.ts';

describe('inputGroups', () => {
	const cnn = makeModel('cnn', ['en'], { display_name: 'CNN' });
	const resnet = makeModel('resnet', ['en'], {
		display_name: 'ResNet',
		features: { ...FEATURES, mean: -40, std: 20 }
	});
	const wide = makeModel('wide', ['en'], {
		display_name: 'Wide',
		features: { ...FEATURES, n_mels: 128 }
	});
	const predictions = ['cnn', 'resnet', 'wide'].map((id) => makePrediction(id, { anger: 1 }));

	it('shows models that differ only in mean and std as one picture', () => {
		const groups = inputGroups(predictions, [cnn, resnet, wide]);
		expect(groups.map((group) => group.names)).toEqual([['CNN', 'ResNet'], ['Wide']]);
	});

	it("skips a prediction whose model isn't known", () => {
		expect(inputGroups(predictions, [cnn])).toHaveLength(1);
	});
});

describe('heardWindows', () => {
	it('lists each stretch the models heard once', () => {
		const predictions = [
			makePrediction('cnn', { anger: 1 }, [0.5, 3.5]),
			makePrediction('resnet', { anger: 1 }, [0.501, 3.501]),
			makePrediction('long', { anger: 1 }, [0, 4])
		];
		expect(heardWindows(predictions)).toEqual([
			[0.5, 3.5],
			[0, 4]
		]);
	});

	it('skips an answer from a server too old to give its window', () => {
		const old = { ...makePrediction('cnn', { anger: 1 }), window_s: undefined };
		expect(heardWindows([old])).toEqual([]);
	});
});
