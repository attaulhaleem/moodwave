import { describe, expect, it } from 'vitest';
import { makePrediction } from '#lib/testData.ts';
import { emotionRows, verdictOf } from '#lib/verdict.ts';

describe('verdictOf', () => {
	it('takes the emotion most models put first', () => {
		const verdict = verdictOf([
			makePrediction('a', { anger: 0.7, fear: 0.3 }),
			makePrediction('b', { anger: 0.6, fear: 0.4 }),
			makePrediction('c', { anger: 0.2, fear: 0.8 })
		]);
		expect(verdict.label).toBe('anger');
		expect(verdict.votes).toBe(2);
		expect(verdict.total).toBe(3);
		expect(verdict.others).toEqual([{ label: 'fear', votes: 1 }]);
	});

	it('breaks a tie by the higher average probability', () => {
		const verdict = verdictOf([
			makePrediction('a', { anger: 0.9, fear: 0.1 }),
			makePrediction('b', { anger: 0.45, fear: 0.55 })
		]);
		expect(verdict.label).toBe('anger');
		expect(verdict.probability).toBeCloseTo(0.675);
	});

	it("counts a model that doesn't know an emotion as 0 for it", () => {
		const verdict = verdictOf([
			makePrediction('a', { boredom: 0.6, anger: 0.4 }),
			makePrediction('b', { anger: 0.3, sadness: 0.7 })
		]);
		expect(verdict.label).toBe('sadness'); // 0.35 on average, against boredom's 0.3
	});
});

describe('emotionRows', () => {
	it('lists every emotion, most likely first', () => {
		const rows = emotionRows([
			makePrediction('a', { anger: 0.8, fear: 0.2 }),
			makePrediction('b', { fear: 0.5, boredom: 0.5 })
		]);
		expect(rows.map((row) => row.label)).toEqual(['anger', 'fear', 'boredom']);
		expect(rows[1].probability).toBeCloseTo(0.35);
	});

	it("splits each average into the models' parts, which add up to it", () => {
		const [anger] = emotionRows([
			makePrediction('a', { anger: 0.25, fear: 0.75 }),
			makePrediction('b', { anger: 0.1, fear: 0.9 })
		]).filter((row) => row.label === 'anger');
		expect(anger.parts.map((part) => part.id)).toEqual(['a', 'b']);
		expect(anger.parts.map((part) => part.probability)).toEqual([0.25, 0.1]);
		expect(anger.parts[0].share + anger.parts[1].share).toBeCloseTo(anger.probability);
	});

	it("gives a model no part in an emotion it doesn't know", () => {
		const rows = emotionRows([
			makePrediction('a', { anger: 0.8, boredom: 0.2 }),
			makePrediction('b', { anger: 1 })
		]);
		const boredom = rows.find((row) => row.label === 'boredom');
		expect(boredom?.parts.map((part) => part.id)).toEqual(['a']);
	});
});
