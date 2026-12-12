// Time-based motion for the M03 scene. Each update depends only on the requested frame.
export const clamp = value => Math.min(1, Math.max(0, value));
export const lerp = (start, end, fraction) => start + (end - start) * fraction;
export const invLerp = (start, end, value) => clamp((value - start) / (end - start));

export const ease = {
  outCubic: value => 1 - (1 - value) ** 3,
  inOutCubic: value => value < 0.5 ? 4 * value ** 3 : 1 - (-2 * value + 2) ** 3 / 2,
  inOutQuart: value => value < 0.5 ? 8 * value ** 4 : 1 - (-2 * value + 2) ** 4 / 2,
  outExpo: value => value === 0 ? 0 : 1 - 2 ** (-10 * value),
  breath: (time, period) => Math.sin(time * 2 * Math.PI / period),
};

export const SPRING_PRESETS = {
  soft: { decay: 6, frequency: 8 },
  crisp: { decay: 9, frequency: 12 },
  snappy: { decay: 13, frequency: 18 },
};

export function spring(time, { decay, frequency }) {
  if (time <= 0) return 0;
  const phase = frequency * time;
  return 1 - Math.exp(-decay * time) * (Math.cos(phase) + decay / frequency * Math.sin(phase));
}

export function createAuraField(host, layers) {
  const glows = layers.map(layer => {
    const glow = document.createElement('div');
    Object.assign(glow.style, {
      position: 'absolute',
      left: (layer.x - layer.rx) + 'px',
      top: (layer.y - layer.ry) + 'px',
      width: 2 * layer.rx + 'px',
      height: 2 * layer.ry + 'px',
      background: `radial-gradient(ellipse at center, ${layer.color}, transparent 70%)`,
    });
    host.append(glow);
    return glow;
  });
  return {
    update(time, opacity, scale) {
      layers.forEach((layer, index) => {
        const phase = time * 2 * Math.PI / layer.period + layer.phase;
        const x = Math.sin(phase) * layer.driftX;
        const y = Math.cos(phase) * layer.driftY;
        glows[index].style.opacity = opacity * layer.opacity;
        glows[index].style.transform = `translate3d(${x}px, ${y}px, 0) scale(${scale})`;
      });
    },
  };
}

export function renderBackdropTexture(canvas, { width, height, color }) {
  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext('2d');
  context.fillStyle = color;
  context.fillRect(Math.floor(width / 3), 0, 1, height);
  context.fillRect(Math.floor(2 * width / 3), 0, 1, height);
  context.fillRect(0, Math.floor(height / 2), width, 1);
}

export function capsuleLightSweep(width, height, phase, fraction) {
  const length = 2 * (width + height);
  return { dashArray: `${length * fraction} ${length * (1 - fraction)}`, dashOffset: -phase * length };
}
