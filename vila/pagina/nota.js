function nota(f, dura, tipo = 'sine', vol = .06, quando = 0, fim = f, ataque = .005) {
  const t = audio.currentTime + quando, o = audio.createOscillator(), v = audio.createGain();
  o.type = tipo; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, fim), t + dura);
  v.gain.setValueAtTime(.0001, t); v.gain.exponentialRampToValueAtTime(vol, t + ataque); v.gain.exponentialRampToValueAtTime(.0001, t + dura); o.connect(v).connect(saida); o.start(t); o.stop(t + dura + .02);
}
function ruido(dura, vol, corte) { const n = audio.sampleRate * dura | 0, b = audio.createBuffer(1, n, audio.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2; const s = audio.createBufferSource(), f = audio.createBiquadFilter(), v = audio.createGain(); s.buffer = b; f.type = 'lowpass'; f.frequency.value = corte; v.gain.value = vol; s.connect(f).connect(v).connect(saida); s.start(); }
