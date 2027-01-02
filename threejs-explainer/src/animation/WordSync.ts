import { Timeline } from './Timeline';

export interface WordTiming {
  word: string;
  start: number;
  end: number;
  shot?: string;
  index: number;
}

export class WordSync {
  private _timeline: Timeline;
  private _words: WordTiming[] = [];
  private _currentIndex = 0;

  constructor(timeline: Timeline) {
    this._timeline = timeline;
  }

  loadFromJSON(data: { words: WordTiming[] }): void {
    this._words = data.words || [];
    this._currentIndex = 0;
  }

  // For demo: generate word timings from script
  generateFromScript(script: string, duration: number): void {
    const words = script.trim().split(/\s+/);
    const wordCount = words.length;
    const avgDuration = duration / wordCount;

    this._words = words.map((word, i) => ({
      word: word.replace(/[.,!?]/g, ''),
      start: i * avgDuration,
      end: (i + 1) * avgDuration,
      index: i
    }));
  }

  update(elapsed: number): void {
    while (this._currentIndex < this._words.length && this._words[this._currentIndex].end < elapsed) {
      this._currentIndex++;
    }
  }

  getCurrentWord(): WordTiming | null {
    if (this._currentIndex >= this._words.length) return null;
    return this._words[this._currentIndex];
  }

  getWordAt(index: number): WordTiming | null {
    return this._words[index] || null;
  }

  getAllWords(): WordTiming[] { return this._words; }
  getCurrentIndex(): number { return this._currentIndex; }
}