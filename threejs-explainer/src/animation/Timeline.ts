export class Timeline {
  private _markers: Map<string, number> = new Map();
  private _duration = 0;

  setDuration(duration: number): void { this._duration = duration; }
  getDuration(): number { return this._duration; }

  addMarker(name: string, time: number): void { this._markers.set(name, time); }
  getMarker(name: string): number { return this._markers.get(name) ?? 0; }
  hasMarker(name: string): boolean { return this._markers.has(name); }

  getProgress(elapsed: number): number { return Math.min(elapsed / this._duration, 1); }
  getTimeUntil(marker: string, elapsed: number): number { return Math.max(0, this.getMarker(marker) - elapsed); }

  // Phase helpers
  getPhase(elapsed: number): 'intro' | 'problem' | 'solution' | 'payoff' | 'cta' | 'outro' {
    if (elapsed < 15) return 'intro';
    if (elapsed < 45) return 'problem';
    if (elapsed < 85) return 'solution';
    if (elapsed < 110) return 'payoff';
    if (elapsed < 125) return 'cta';
    return 'outro';
  }

  update(elapsed: number): void {
    // Can trigger events at markers
  }
}