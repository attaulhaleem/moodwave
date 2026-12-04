/**
 * How each emotion tends to sound, to follow "anger tends to sound …". The labels are those in
 * core/src/core/emotions.py.
 */
export const EMOTION_CUES: Record<string, string> = {
	anger: 'loud and fast, with high, widely varying pitch and a tense voice',
	happiness: 'bright, with raised pitch and a lively melody',
	sadness: 'quiet and slow, with low, flat pitch and a breathy voice',
	fear: 'high and fast, irregular, sometimes trembling',
	disgust: 'slow, with lowered pitch and a creaky or nasal voice',
	surprise: 'short, with a sudden jump in pitch and a rising melody',
	neutral: "like the speaker's everyday voice: the baseline for every other emotion",
	calm: 'soft and steady, with relaxed, even pitch',
	boredom: 'slow and quiet, with low, flat pitch'
};

/** A face for each emotion, shown next to the verdict. */
export const EMOTION_EMOJI: Record<string, string> = {
	anger: '😠',
	happiness: '😄',
	sadness: '😢',
	fear: '😨',
	disgust: '🤢',
	surprise: '😲',
	neutral: '😐',
	calm: '😌',
	boredom: '🥱'
};

/** How each emotion makes a voice sound, to follow "Try sounding …". */
export const EMOTION_ADJECTIVES: Record<string, string> = {
	anger: 'angry',
	happiness: 'happy',
	sadness: 'sad',
	fear: 'scared',
	disgust: 'disgusted',
	surprise: 'surprised',
	neutral: 'neutral',
	calm: 'calm',
	boredom: 'bored'
};
