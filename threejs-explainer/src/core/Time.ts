// Time management
export class Time {
  public elapsed = 0;
  public delta = 0;
  public frame = 0;
  public fps = 60;
  private _startTime = 0;
  private _paused = false;

  update(delta: number): void {
    if (this._paused) return;
    this.delta = delta;
    this.elapsed += delta;
    this.frame++;
    this.fps = 1 / delta;
  }

  pause(): void { this._paused = true; }
  resume(): void { this._paused = false; }
  reset(): void { this.elapsed = 0; this.frame = 0; }
  getProgress(duration: number): number { return Math.min(this.elapsed / duration, 1); }
}