let audioCtx = null;

function getContext() {
  if (typeof window === 'undefined') return null;
  const AudioContextClass = window.AudioContext || window.webkitAudioContext;
  if (!AudioContextClass) return null;
  if (!audioCtx) {
    audioCtx = new AudioContextClass();
  }
  if (audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {});
  }
  return audioCtx;
}

function playTone(freq, duration, type = 'sine', volume = 0.25, delay = 0) {
  const ctx = getContext();
  if (!ctx) return;

  const start = ctx.currentTime + delay;
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, start);

  gain.gain.setValueAtTime(Math.max(0.001, volume * 0.35), start);
  gain.gain.exponentialRampToValueAtTime(0.001, start + duration);

  osc.connect(gain);
  gain.connect(ctx.destination);
  osc.start(start);
  osc.stop(start + duration);
}

export function playSound(effect, enabled = true, volume = 0.6) {
  if (!enabled || volume <= 0) return;

  switch (effect) {
    case 'move':
      playTone(130, 0.08, 'triangle', volume);
      break;
    case 'turn':
      playTone(220, 0.05, 'sine', volume * 0.6);
      break;
    case 'bump':
      playTone(90, 0.16, 'sawtooth', volume);
      break;
    case 'shoot':
      playTone(540, 0.12, 'sawtooth', volume);
      playTone(260, 0.16, 'triangle', volume * 0.7, 0.05);
      break;
    case 'scream':
      playTone(620, 0.15, 'sawtooth', volume);
      playTone(340, 0.3, 'sawtooth', volume, 0.1);
      break;
    case 'grab':
      playTone(587, 0.1, 'sine', volume);
      playTone(880, 0.18, 'sine', volume, 0.08);
      break;
    case 'victory':
      playTone(523, 0.14, 'triangle', volume, 0);
      playTone(659, 0.14, 'triangle', volume, 0.12);
      playTone(784, 0.25, 'triangle', volume, 0.24);
      break;
    case 'defeat':
      playTone(180, 0.2, 'sawtooth', volume, 0);
      playTone(110, 0.35, 'sawtooth', volume, 0.16);
      break;
    default:
      break;
  }
}
