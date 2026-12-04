const canvas = document.querySelector('#paper-fan');
const hero = canvas?.closest('.research-hero');
const poster = hero?.querySelector('.paper-fan-poster');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const mobileLayout = window.matchMedia('(max-width: 760px)');

const paperCount = 5;
const cardWidth = 6.5;
const cardHeight = 7.4;
const cardThickness = 0.055;
const paperTitles = [
  'Retrieval with evidence in view',
  'A map of questions in a growing field',
  'Reading context across long documents',
  'Methods for comparing research systems',
  'From discovery to a source-backed answer'
];
const publicationLines = [
  'JOURNAL OF COMPUTATIONAL INQUIRY / VOL. 08, 2025',
  'PROCEEDINGS OF KNOWLEDGE SYSTEMS / 2024',
  'RESEARCH METHODS QUARTERLY / VOL. 12, 2025',
  'CONFERENCE ON EVIDENCE AND COMPUTATION / 2023',
  'JOURNAL OF OPEN RESEARCH SYSTEMS / VOL. 06, 2024'
];
const authorLines = [
  'M. Chen, A. Okafor, J. Laurent',
  'R. Silva, N. Petrov, S. Iqbal',
  'T. Morgan, Y. Park, E. Mensah',
  'L. Fischer, P. Nair, D. Alvarez',
  'A. Rahman, I. Novak, C. Bennett'
];
const paperTones = ['#FCFBF7', '#F8F8F5', '#FBF9F3', '#F8F7F2', '#FDFCF9'];

function makeRandom(seed) {
  let value = seed >>> 0;
  return () => {
    value = (value * 1664525 + 1013904223) >>> 0;
    return value / 4294967296;
  };
}

function drawText(context, text, x, y, font, color = '#25334F') {
  context.font = font;
  context.fillStyle = color;
  context.fillText(text, x, y);
}

function drawRuleLines(context, x, y, width, count, step = 14, seed = 0) {
  const random = makeRandom(seed + 29);
  context.lineCap = 'round';
  for (let index = 0; index < count; index += 1) {
    context.beginPath();
    context.strokeStyle = index % 5 === 0 ? '#C2CDDF' : '#D7DCE5';
    context.lineWidth = index % 5 === 0 ? 1.2 : 1;
    context.moveTo(x, y + index * step);
    context.lineTo(x + width * (0.58 + random() * 0.42), y + index * step);
    context.stroke();
  }
}

function drawChart(context, x, y, width, height, variant) {
  context.strokeStyle = '#AAB7CF';
  context.lineWidth = 1.4;
  context.beginPath();
  context.moveTo(x + 24, y + 8);
  context.lineTo(x + 24, y + height - 19);
  context.lineTo(x + width - 7, y + height - 19);
  context.stroke();
  for (let index = 0; index < 3; index += 1) {
    const barHeight = height * (0.25 + ((index * 7 + variant * 3) % 9) / 18);
    context.fillStyle = ['#7C91C6', '#B9C8E2', '#526FD1'][index];
    context.fillRect(x + 43 + index * 36, y + height - 20 - barHeight, 17, barHeight);
  }
  context.strokeStyle = '#D5DCE7';
  context.beginPath();
  context.moveTo(x + 26, y + height * 0.48);
  context.lineTo(x + width - 8, y + height * 0.48);
  context.stroke();
}

function drawDiagram(context, x, y, width, variant) {
  const nodes = [
    [x + 24, y + 25], [x + width * 0.48, y + 14], [x + width - 25, y + 28],
    [x + width * 0.32, y + 73], [x + width * 0.72, y + 70]
  ];
  context.strokeStyle = '#A9B8D2';
  context.lineWidth = 1.5;
  [[0, 1], [1, 2], [0, 3], [1, 3], [1, 4], [2, 4], [3, 4]].forEach(([from, to]) => {
    context.beginPath();
    context.moveTo(...nodes[from]);
    context.lineTo(...nodes[to]);
    context.stroke();
  });
  nodes.forEach(([cx, cy], index) => {
    context.beginPath();
    context.fillStyle = index === variant % nodes.length ? '#526FD1' : '#EDF1F7';
    context.strokeStyle = index === variant % nodes.length ? '#526FD1' : '#8296B8';
    context.arc(cx, cy, 8 + index % 2, 0, Math.PI * 2);
    context.fill();
    context.stroke();
  });
}

function drawPaper(THREE, renderer, index) {
  const width = 512;
  const height = 706;
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext('2d');
  const random = makeRandom(7581 + index * 197);
  const variant = index % 5;
  context.fillStyle = paperTones[index % paperTones.length];
  context.fillRect(0, 0, width, height);

  // Fine, low-contrast fibers give the papers a matte stock rather than a flat UI surface.
  for (let grain = 0; grain < 480; grain += 1) {
    const alpha = 0.018 + random() * 0.025;
    context.fillStyle = `rgba(65, 73, 86, ${alpha})`;
    context.fillRect(random() * width, random() * height, 1 + random() * 2.2, 0.5 + random());
  }

  const left = 47;
  const right = width - 47;
  const contentWidth = right - left;
  drawText(context, publicationLines[index], left, 43, '500 9px "IBM Plex Sans", Arial, sans-serif', '#596783');
  context.textAlign = 'right';
  drawText(context, 'SPECIMEN / NOT A SOURCE', right, 43, '500 8px "IBM Plex Mono", monospace', '#707C91');
  context.textAlign = 'left';
  context.strokeStyle = '#C7CFDA';
  context.beginPath();
  context.moveTo(left, 57);
  context.lineTo(right, 57);
  context.stroke();

  const title = paperTitles[index];
  const titleLines = title.length > 27 ? [title.slice(0, title.lastIndexOf(' ', 25)), title.slice(title.lastIndexOf(' ', 25) + 1)] : [title];
  titleLines.forEach((line, lineIndex) => drawText(context, line, left, 104 + lineIndex * 36, '500 27px Georgia, "Times New Roman", serif', '#17233B'));
  const authorsY = 104 + titleLines.length * 36 + 5;
  drawText(context, authorLines[index], left, authorsY, '500 11px "IBM Plex Sans", Arial, sans-serif', '#42516B');
  drawText(context, 'Illustrative Research Group / Example Institution', left, authorsY + 18, '400 9px "IBM Plex Sans", Arial, sans-serif', '#718096');
  context.strokeStyle = '#D2D8E2';
  context.beginPath();
  context.moveTo(left, authorsY + 31);
  context.lineTo(right, authorsY + 31);
  context.stroke();

  const bodyTop = authorsY + 60;
  if (variant === 0 || variant === 3) {
    drawText(context, 'ABSTRACT', left, bodyTop, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 20, contentWidth, 5, 13, index);
    drawText(context, variant === 0 ? '1  /  INTRODUCTION' : '2  /  THE FIELD', left, bodyTop + 108, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 129, contentWidth, 4, 13, index + 3);
    drawText(context, 'FIG. 1 · SCHEMATIC FRAMEWORK', left, bodyTop + 207, '500 9px "IBM Plex Mono", monospace', '#707C91');
    drawDiagram(context, left + 14, bodyTop + 220, contentWidth - 28, index);
    if (variant === 3) {
      drawText(context, '3  /  NOTES', left, bodyTop + 329, '600 10px "IBM Plex Mono", monospace', '#334562');
      drawRuleLines(context, left, bodyTop + 348, contentWidth, 4, 12, index + 7);
    }
  } else if (variant === 1) {
    drawText(context, 'ABSTRACT', left, bodyTop, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 20, contentWidth, 4, 13, index);
    drawText(context, '1  /  BACKGROUND', left, bodyTop + 95, '600 10px "IBM Plex Mono", monospace', '#334562');
    const gutter = 22;
    const colWidth = (contentWidth - gutter) / 2;
    drawRuleLines(context, left, bodyTop + 114, colWidth, 9, 13, index + 5);
    drawRuleLines(context, left + colWidth + gutter, bodyTop + 114, colWidth, 9, 13, index + 9);
    drawText(context, 'FIG. 2 · SCHEMATIC COMPARISON', left, bodyTop + 257, '500 9px "IBM Plex Mono", monospace', '#707C91');
    drawChart(context, left + 20, bodyTop + 272, contentWidth - 40, 117, index);
  } else if (variant === 2) {
    drawText(context, 'ABSTRACT', left, bodyTop, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 20, contentWidth, 5, 13, index);
    drawText(context, 'MODEL / EQUATION', left, bodyTop + 116, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawText(context, 'f(x) = Σᵢ wᵢ · eᵢ', left + 18, bodyTop + 151, 'italic 22px Georgia, serif', '#425783');
    drawText(context, '2  /  OBSERVATIONS', left, bodyTop + 199, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 218, contentWidth, 5, 13, index + 2);
    drawText(context, 'FIG. 3 · ILLUSTRATIVE MEASURES', left, bodyTop + 300, '500 9px "IBM Plex Mono", monospace', '#707C91');
    drawChart(context, left + 18, bodyTop + 315, contentWidth - 36, 100, index + 2);
  } else {
    drawText(context, 'ABSTRACT', left, bodyTop, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 20, contentWidth, 4, 13, index);
    drawText(context, '1  /  RELATED QUESTIONS', left, bodyTop + 93, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 113, contentWidth, 4, 13, index + 5);
    drawText(context, '2  /  AN OPEN FRAMEWORK', left, bodyTop + 177, '600 10px "IBM Plex Mono", monospace', '#334562');
    drawRuleLines(context, left, bodyTop + 197, contentWidth, 4, 13, index + 11);
    drawText(context, 'REFERENCE PLACEHOLDERS', left, bodyTop + 278, '600 9px "IBM Plex Mono", monospace', '#707C91');
    drawRuleLines(context, left, bodyTop + 297, contentWidth * 0.88, 3, 12, index + 19);
  }

  context.strokeStyle = '#C7CFDA';
  context.beginPath();
  context.moveTo(left, height - 47);
  context.lineTo(right, height - 47);
  context.stroke();
  drawText(context, 'ILLUSTRATIVE DOCUMENT · NO RETRIEVED RECORD', left, height - 27, '500 8px "IBM Plex Mono", monospace', '#7A8495');
  drawText(context, `PAGE ${String(index + 1).padStart(2, '0')}`, right - 45, height - 27, '500 8px "IBM Plex Mono", monospace', '#7A8495');

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  return texture;
}

if (canvas && hero && poster) {
  if (reducedMotion.matches || mobileLayout.matches || !('IntersectionObserver' in window)) poster.classList.add('is-static-fan');

  if (!reducedMotion.matches && !mobileLayout.matches && 'IntersectionObserver' in window) {
    let renderer;
    let frame = 0;
    let visible = false;
    let scrollQueued = false;
    let elapsed = 0;
    let previousFrame = 0;
    let pointerActive = 0;
    let pointer = null;
    let pointerWorld = null;
    let pointerValid = false;
    let hoveredCard = null;

    try {
      const THREE = await import('https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.js');
      pointer = new THREE.Vector2();
      pointerWorld = new THREE.Vector2();
      // Rebind helpers which create textures only after the module is ready.
      renderer = new THREE.WebGLRenderer({canvas, alpha: true, antialias: true, powerPreference: 'low-power'});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, mobileLayout.matches ? 1 : 1.35));
      renderer.setSize(hero.clientWidth, hero.clientHeight, false);
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.03;
      renderer.shadowMap.enabled = false;

      const scene = new THREE.Scene();
      const darkTheme = document.documentElement.dataset.theme === 'dark';
      const camera = new THREE.PerspectiveCamera(mobileLayout.matches ? 50 : 38, hero.clientWidth / hero.clientHeight, 0.1, 100);
      camera.position.set(0, mobileLayout.matches ? 8.2 : 6.8, 14.5);
      camera.lookAt(0, 1.15, -5.2);

      scene.add(new THREE.HemisphereLight(0xf3f5ff, 0x737b91, 1.65));
      const keyLight = new THREE.DirectionalLight(0xfffdf9, 1.35);
      keyLight.position.set(-7, 11, 8);
      scene.add(keyLight);
      const cursorLight = new THREE.PointLight(darkTheme ? 0xaab8ff : 0x829aff, 0, 7, 2);
      scene.add(cursorLight);

      const cards = [];
      const cardGeometry = new THREE.BoxGeometry(cardWidth, cardHeight, cardThickness);
      const faceGeometry = new THREE.PlaneGeometry(cardWidth - 0.025, cardHeight - 0.025);
      const backGeometry = new THREE.PlaneGeometry(cardWidth - 0.025, cardHeight - 0.025);
      const fanGroup = new THREE.Group();
      scene.add(fanGroup);
      const count = paperCount;
      const fanRadius = mobileLayout.matches ? 6 : 10.5;
      const fanSpan = mobileLayout.matches ? 2 : 2.05;
      const fanScale = mobileLayout.matches ? 0.5 : 1;
      const paperScale = mobileLayout.matches ? 0.4 : 1;
      const mobileSceneOffset = mobileLayout.matches ? -2.2 : 0;
      const baseY = mobileLayout.matches ? 2.8 : 0.5;
      fanGroup.scale.setScalar(fanScale);

      for (let index = 0; index < count; index += 1) {
        const normalized = count === 1 ? 0 : index / (count - 1) * 2 - 1;
        const angle = normalized * fanSpan * 0.5;
        const texture = drawPaper(THREE, renderer, index);
        const faceMaterial = new THREE.MeshBasicMaterial({
          map: texture,
          color: '#FFFFFF',
          toneMapped: false,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 1
        });
        const edgeMaterial = new THREE.MeshStandardMaterial({color: '#F1EEE6', roughness: 0.96, transparent: true});
        const backMaterial = new THREE.MeshStandardMaterial({color: '#F8F6F0', roughness: 0.96, side: THREE.DoubleSide, transparent: true});
        const card = new THREE.Group();
        const shell = new THREE.Mesh(cardGeometry, edgeMaterial);
        const face = new THREE.Mesh(faceGeometry, faceMaterial);
        face.position.z = cardThickness * 0.5 + 0.003;
        const back = new THREE.Mesh(backGeometry, backMaterial);
        back.position.z = -cardThickness * 0.5 - 0.003;
        card.add(shell, face, back);
        card.userData = {
          index,
          normalized,
          angle,
          face,
          materials: [faceMaterial, edgeMaterial, backMaterial],
          final: {
            x: Math.sin(angle) * fanRadius,
            y: baseY - Math.abs(normalized) * (mobileLayout.matches ? 0.45 : 0.9),
            z: -5.8 + (1 - Math.abs(normalized)) * 0.65 + index * 0.012 + (index === Math.floor(count / 2) ? 0.7 : 0),
            rx: -0.22 + Math.abs(normalized) * 0.06,
            ry: normalized * 0.24,
            rz: -angle * 0.2,
            scale: paperScale * (index === Math.floor(count / 2) ? 1.08 : 1)
          }
        };
        card.position.set(index * 0.018, index * 0.027, -6.3 + index * 0.034);
        card.rotation.set(-0.22, 0, -0.028 * index);
        card.scale.setScalar(0.94 * card.userData.final.scale);
        fanGroup.add(card);
        cards.push(card);
      }

      const raycaster = new THREE.Raycaster();
      const interactionPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -baseY);
      const localPointer = new THREE.Vector3();
      const cardMeshes = cards.map((card) => card.userData.face);
      const introDuration = 0.82;
      const introStagger = 0.2;
      const easeOutBack = (value) => {
        const c1 = 1.35;
        const c3 = c1 + 1;
        return 1 + c3 * (value - 1) ** 3 + c1 * (value - 1) ** 2;
      };
      let scrollProgress = 0;
      function render(now) {
        frame = 0;
        if (!visible || document.hidden || reducedMotion.matches) return;
        const delta = Math.min((now - (previousFrame || now)) / 1000, 0.05);
        previousFrame = now;
        elapsed += delta;
        const bounds = hero.getBoundingClientRect();
        scrollProgress = THREE.MathUtils.clamp(-bounds.top / Math.max(hero.clientHeight, 1), 0, 1);
        const gust = Math.sin(elapsed * 0.62) * 0.045 + Math.pow(Math.max(0, Math.sin(elapsed * 0.34 + 1.1)), 8) * 0.11;

        if (pointerValid && pointerActive) {
          raycaster.setFromCamera(pointer, camera);
          const intersections = raycaster.intersectObjects(cardMeshes, false);
          const nextHovered = intersections.length ? intersections[0].object.parent : null;
          hoveredCard = nextHovered;
          if (raycaster.ray.intersectPlane(interactionPlane, localPointer)) pointerWorld.set(localPointer.x, localPointer.z);
        } else hoveredCard = null;

        cards.forEach((card) => {
          const data = card.userData;
          const staggerStart = data.index * introStagger;
          const open = easeOutBack(THREE.MathUtils.clamp((elapsed - staggerStart) / introDuration, 0, 1));
          const settle = Math.min(1, (elapsed - staggerStart) / (introDuration + 0.2));
          const fan = Math.min(1.12, open) * THREE.MathUtils.smoothstep(settle, 0, 1);
          const emergence = THREE.MathUtils.smoothstep(elapsed, staggerStart, staggerStart + 0.24);
          const idle = THREE.MathUtils.smoothstep(elapsed - (introDuration + (count - 1) * introStagger), 0.1, 0.7);
          const near = pointerValid && pointerActive
            ? Math.exp(-Math.hypot(pointerWorld.x - data.final.x, pointerWorld.y - data.final.y) * 0.27)
            : 0;
          const isHovered = card === hoveredCard;
          const hoverLift = isHovered ? 0.55 : near * 0.12;
          const targetX = data.final.x * fan + Math.sin(elapsed * 0.72 + data.index * 0.8) * 0.035 * idle + gust * data.normalized * idle + (pointerWorld.x - data.final.x) * near * 0.035;
          const targetY = data.final.y * fan + Math.sin(elapsed * 0.86 + data.index * 1.19) * 0.045 * idle + hoverLift;
          const targetZ = data.final.z + fan * 0.18 + hoverLift * 0.7 + near * 0.12 - scrollProgress * 1.55;
          const targetRz = data.final.rz * fan + Math.sin(elapsed * 0.5 + data.index) * 0.009 * idle - (pointer.x * 0.018 * near);
          const targetRx = data.final.rx + (isHovered ? -0.13 : 0) + Math.sin(elapsed * 0.65 + data.index * 0.56) * 0.009 * idle;
          const targetRy = data.final.ry + (isHovered ? pointer.x * 0.12 : pointer.x * near * 0.035);
          const smooth = 1 - Math.exp(-delta * (isHovered ? 12 : 8));
          card.position.x = THREE.MathUtils.lerp(card.position.x, targetX, smooth);
          card.position.y = THREE.MathUtils.lerp(card.position.y, targetY, smooth);
          card.position.z = THREE.MathUtils.lerp(card.position.z, targetZ, smooth);
          card.rotation.x = THREE.MathUtils.lerp(card.rotation.x, targetRx, smooth);
          card.rotation.y = THREE.MathUtils.lerp(card.rotation.y, targetRy, smooth);
          card.rotation.z = THREE.MathUtils.lerp(card.rotation.z, targetRz, smooth);
          card.scale.setScalar(data.final.scale * (0.94 + fan * 0.06) * (isHovered ? 1.055 : 1) * (1 - scrollProgress * 0.07));
          const opacity = emergence * Math.max(0.18, 1 - scrollProgress * 0.76);
          data.materials.forEach((material) => { material.opacity = opacity; material.transparent = opacity < 1; });
        });

        fanGroup.position.y = mobileSceneOffset - scrollProgress * 0.35;
        camera.position.x = Math.sin(scrollProgress * 0.4) * 0.24;
        camera.position.y = (mobileLayout.matches ? 8.2 : 6.8) - scrollProgress * 0.28;
        camera.lookAt(0, 1.15 - scrollProgress * 0.1, -5.2 - scrollProgress * 0.55);
        cursorLight.position.set(pointerWorld.x, baseY + 1.8, pointerWorld.y);
        cursorLight.intensity = THREE.MathUtils.damp(cursorLight.intensity, pointerActive && pointerValid ? 0.2 : 0, 4.5, delta);
        renderer.render(scene, camera);
        canvas.classList.add('is-ready');
        poster.classList.add('is-hidden');
        frame = window.requestAnimationFrame(render);
      }

      function requestRender() {
        if (!frame && visible && !document.hidden && !reducedMotion.matches) frame = window.requestAnimationFrame(render);
      }

      hero.addEventListener('pointermove', (event) => {
        if (event.pointerType === 'touch' || mobileLayout.matches) return;
        const rect = hero.getBoundingClientRect();
        pointer.set(((event.clientX - rect.left) / rect.width) * 2 - 1, -((event.clientY - rect.top) / rect.height) * 2 + 1);
        pointerValid = true;
        pointerActive = !event.target.closest('button, a, textarea, input') ? 1 : 0;
        requestRender();
      }, {passive: true});
      hero.addEventListener('pointerleave', () => {
        pointerActive = 0;
        pointerValid = false;
        requestRender();
      }, {passive: true});

      const observer = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        if (visible) {
          previousFrame = 0;
          requestRender();
        } else {
          cancelAnimationFrame(frame);
          frame = 0;
          previousFrame = 0;
        }
      }, {threshold: 0.01});
      observer.observe(hero);
      window.addEventListener('scroll', () => {
        if (scrollQueued) return;
        scrollQueued = true;
        requestAnimationFrame(() => {
          scrollQueued = false;
          requestRender();
        });
      }, {passive: true});
      window.addEventListener('resize', () => {
        const width = hero.clientWidth;
        const height = hero.clientHeight;
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, mobileLayout.matches ? 1 : 1.35));
        camera.aspect = width / height;
        camera.fov = mobileLayout.matches ? 50 : 38;
        camera.position.y = mobileLayout.matches ? 8.2 : 6.8;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height, false);
        fanGroup.scale.setScalar(mobileLayout.matches ? 0.56 : 1);
        requestRender();
      }, {passive: true});
      document.addEventListener('visibilitychange', () => {
        if (document.hidden) {
          cancelAnimationFrame(frame);
          frame = 0;
          previousFrame = 0;
        } else requestRender();
      });
      reducedMotion.addEventListener('change', (event) => {
        if (event.matches) {
          cancelAnimationFrame(frame);
          frame = 0;
          poster.classList.remove('is-hidden');
          poster.classList.add('is-static-fan');
          canvas.classList.remove('is-ready');
        } else window.location.reload();
      });
      const themeObserver = new MutationObserver(() => {
        const dark = document.documentElement.dataset.theme === 'dark';
        cursorLight.color.set(dark ? 0xaab8ff : 0x829aff);
        requestRender();
      });
      themeObserver.observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
      window.addEventListener('pagehide', () => {
        observer.disconnect();
        themeObserver.disconnect();
        cancelAnimationFrame(frame);
        cardGeometry.dispose();
        faceGeometry.dispose();
        backGeometry.dispose();
        cards.forEach((card) => {
          card.userData.materials[0].map.dispose();
          card.userData.materials.forEach((material) => material.dispose());
        });
        renderer.dispose();
      }, {once: true});

      window.__app = {...window.__app, renderer, scene, camera};
      window.__ready = true;
      requestRender();
    } catch (error) {
      console.warn('Research paper fan static fallback active.', error);
      renderer?.dispose();
      poster.classList.add('is-static-fan');
      canvas.classList.remove('is-ready');
    }
  }
  window.__ready = true;
}
