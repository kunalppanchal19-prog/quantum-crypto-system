import { useEffect, useRef } from "react";
import * as THREE from "three";

/*
  BlochSphere
  -----------
  A 3D Bloch sphere visualization built with Three.js.

  The Bloch sphere is the standard way physicists picture a single qubit:
    • The north pole (top)    = the |0⟩ state
    • The south pole (bottom) = the |1⟩ state
    • Any point on the surface in between = a superposition of |0⟩ and |1⟩

  We draw the qubit's current state as an arrow pointing from the centre of the
  sphere out to its surface. The "theta" prop controls where that arrow points:
    • theta = 0      → arrow points straight up   (pure |0⟩)
    • theta = π/2    → arrow points to the equator (a 50/50 superposition)
    • theta = π      → arrow points straight down  (pure |1⟩)

  Three.js mental model (helpful if you're new to it):
    • Scene    = the 3D world that holds everything
    • Camera   = your eye / point of view into that world
    • Renderer = the engine that draws the scene onto an HTML <canvas>
    • Mesh     = a 3D object = geometry (its shape) + material (its look)
    • We run an animation loop that re-draws every frame (~60 times a second).
*/

// Theme colors, kept here so they're easy to tweak in one place.
const CYAN = 0x22d3ee; // glowing cyan accent
const PURPLE = 0xa855f7; // glowing purple accent

export default function BlochSphere({ theta = 0 }) {
  // A ref to the <div> we'll mount the Three.js <canvas> into.
  const mountRef = useRef(null);

  // A ref that lets us reach the live arrow object from a *separate* effect,
  // so we can re-orient the arrow when `theta` changes without rebuilding
  // the entire scene every time.
  const arrowRef = useRef(null);

  // ---- Effect #1: build the scene ONCE when the component mounts. ----
  useEffect(() => {
    const mount = mountRef.current;
    const width = 280;
    const height = 280;

    // 1) The scene: an empty 3D world.
    const scene = new THREE.Scene();

    // 2) The camera: a perspective ("human eye") camera.
    //    Args: field-of-view, aspect ratio, near clip, far clip.
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
    //    Pull the camera back and slightly up so we look down at the sphere.
    camera.position.set(2.2, 1.6, 2.6);
    camera.lookAt(0, 0, 0);

    // 3) The renderer: draws onto a transparent canvas (alpha: true) so the
    //    dark dashboard background shows through. antialias smooths edges.
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio); // sharp on retina screens
    mount.appendChild(renderer.domElement);

    // 4) Lighting. Materials with "lighting" need light to be visible.
    //    A soft ambient light fills everything, plus a point light for highlights.
    scene.add(new THREE.AmbientLight(0xffffff, 0.6));
    const pointLight = new THREE.PointLight(CYAN, 1.2, 100);
    pointLight.position.set(3, 3, 3);
    scene.add(pointLight);

    // ---- The sphere itself ----
    // A "group" lets us rotate the sphere + axes + labels together as one unit.
    const sphereGroup = new THREE.Group();
    scene.add(sphereGroup);

    // (a) Semi-transparent glassy sphere surface.
    const sphereGeo = new THREE.SphereGeometry(1, 32, 32);
    const sphereMat = new THREE.MeshPhongMaterial({
      color: PURPLE,
      transparent: true,
      opacity: 0.12,
      shininess: 60,
    });
    sphereGroup.add(new THREE.Mesh(sphereGeo, sphereMat));

    // (b) A glowing wireframe overlaid on the surface so you can see its shape.
    const wireGeo = new THREE.SphereGeometry(1, 16, 16);
    const wireMat = new THREE.MeshBasicMaterial({
      color: CYAN,
      wireframe: true,
      transparent: true,
      opacity: 0.18,
    });
    sphereGroup.add(new THREE.Mesh(wireGeo, wireMat));

    // ---- The three coordinate axes (X, Y, Z) ----
    // Helper to draw a colored line between two points.
    const makeAxis = (from, to, color) => {
      const geo = new THREE.BufferGeometry().setFromPoints([from, to]);
      const mat = new THREE.LineBasicMaterial({ color });
      return new THREE.Line(geo, mat);
    };
    // Each axis runs from -1.3 to +1.3 so it pokes slightly out of the sphere.
    // X = red, Y = green, Z = cyan (Z is the |0⟩/|1⟩ vertical axis).
    sphereGroup.add(
      makeAxis(new THREE.Vector3(-1.3, 0, 0), new THREE.Vector3(1.3, 0, 0), 0xff5577)
    );
    sphereGroup.add(
      makeAxis(new THREE.Vector3(0, 0, -1.3), new THREE.Vector3(0, 0, 1.3), 0x55ff99)
    );
    sphereGroup.add(
      makeAxis(new THREE.Vector3(0, -1.3, 0), new THREE.Vector3(0, 1.3, 0), CYAN)
    );

    // ---- Pole labels: |0⟩ at the top, |1⟩ at the bottom ----
    // Three.js can't render text directly, so we paint text onto a 2D canvas
    // and use it as a "sprite" — a flat image that always faces the camera.
    const makeLabel = (text, color) => {
      const canvas = document.createElement("canvas");
      canvas.width = 128;
      canvas.height = 64;
      const ctx = canvas.getContext("2d");
      ctx.fillStyle = color;
      ctx.font = "bold 40px monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, 64, 32);

      const texture = new THREE.CanvasTexture(canvas);
      const sprite = new THREE.Sprite(
        new THREE.SpriteMaterial({ map: texture, transparent: true })
      );
      sprite.scale.set(0.5, 0.25, 1); // size of the label in world units
      return sprite;
    };

    const labelZero = makeLabel("|0⟩", "#22d3ee");
    labelZero.position.set(0, 1.45, 0); // just above the north pole
    sphereGroup.add(labelZero);

    const labelOne = makeLabel("|1⟩", "#a855f7");
    labelOne.position.set(0, -1.45, 0); // just below the south pole
    sphereGroup.add(labelOne);

    // ---- The state vector (the qubit's arrow) ----
    // ArrowHelper(direction, origin, length, color, headLength, headWidth).
    // We start it pointing straight up (the |0⟩ direction). Effect #2 will
    // re-point it whenever `theta` changes.
    const arrow = new THREE.ArrowHelper(
      new THREE.Vector3(0, 1, 0), // initial direction: up
      new THREE.Vector3(0, 0, 0), // origin: centre of the sphere
      1, // length: reaches the surface
      CYAN,
      0.18, // head length
      0.12 // head width
    );
    sphereGroup.add(arrow);
    arrowRef.current = arrow; // expose it to the theta effect

    // ---- The animation loop ----
    // requestAnimationFrame asks the browser to call us again before the next
    // repaint. We slowly spin the whole group for a pleasing 3D effect.
    let frameId;
    const animate = () => {
      frameId = requestAnimationFrame(animate);
      sphereGroup.rotation.y += 0.004; // gentle auto-rotation
      renderer.render(scene, camera);
    };
    animate();

    // ---- Cleanup: runs when the component unmounts. ----
    // Crucial in React so we don't leak GPU memory or keep an animation loop
    // running after the component is gone.
    return () => {
      cancelAnimationFrame(frameId);
      renderer.dispose();
      // Dispose every geometry/material we created.
      scene.traverse((obj) => {
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
          const materials = Array.isArray(obj.material)
            ? obj.material
            : [obj.material];
          materials.forEach((m) => {
            if (m.map) m.map.dispose(); // dispose label textures too
            m.dispose();
          });
        }
      });
      // Remove the <canvas> from the DOM.
      if (renderer.domElement.parentNode === mount) {
        mount.removeChild(renderer.domElement);
      }
    };
  }, []); // empty deps → build the scene only once

  // ---- Effect #2: re-aim the arrow whenever `theta` changes. ----
  useEffect(() => {
    const arrow = arrowRef.current;
    if (!arrow) return;

    // Convert the Bloch angle theta into a 3D direction.
    // theta is measured from the +Y (|0⟩) axis:
    //   y = cos(theta)  → 1 at the top, 0 at the equator, -1 at the bottom
    //   we tilt the in-plane part along X using sin(theta).
    const dir = new THREE.Vector3(
      Math.sin(theta), // x component (spread toward the equator)
      Math.cos(theta), // y component (up/down between |0⟩ and |1⟩)
      0
    ).normalize();

    arrow.setDirection(dir);
  }, [theta]);

  // The div Three.js draws into. Fixed 280×280 box, centered.
  return (
    <div
      ref={mountRef}
      style={{
        width: 280,
        height: 280,
        margin: "0 auto",
      }}
    />
  );
}
