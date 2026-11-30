// One shared AudioContext, created and resumed inside the consent tap (docs/03 §6 "Autoplay").
// Nothing plays before a user gesture: callers check `isUnlocked()`.

let ctx: AudioContext | null = null;
let unlocked = false;

type AudioCtxCtor = typeof AudioContext;

function ctor(): AudioCtxCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as { AudioContext?: AudioCtxCtor; webkitAudioContext?: AudioCtxCtor };
  return w.AudioContext ?? w.webkitAudioContext ?? null;
}

/** MUST be called synchronously inside a user-gesture handler (before any await). */
export function unlockAudioSync(): Promise<void> {
  unlocked = true;
  const C = ctor();
  if (!C) return Promise.resolve();
  try {
    if (!ctx) ctx = new C();
    // A one-sample silent buffer started inside the gesture unlocks iOS Safari.
    const buf = ctx.createBuffer(1, 1, 22050);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(ctx.destination);
    src.start(0);
    return ctx.resume().catch(() => undefined);
  } catch {
    return Promise.resolve();
  }
}

export function isUnlocked(): boolean {
  return unlocked;
}

/** The shared context, or null if Web Audio is unavailable or not yet unlocked. */
export function getAudioContext(): AudioContext | null {
  if (!unlocked) return null;
  // iOS also reports "interrupted" (a call, Siri, another app took audio): resume that too
  if (ctx && ctx.state !== "running" && ctx.state !== "closed") void ctx.resume().catch(() => undefined);
  return ctx;
}
