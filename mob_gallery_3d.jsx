import { useState, useRef, useEffect, useCallback } from "react";
import * as THREE from "three";

// Base64 textures for each mob
const TEXTURES = {
  zombie: "data:image/png;base64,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",
  skeleton: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAAAgCAMAAACVQ462AAAAJFBMVEUAAACtq628vLzT09PLyclJSUmCgoLj4+N5dnaOjY6lpaWXl5fGmX44AAAAAXRSTlMAQObYZgAAAWdJREFUeNqllAGOrDAMQ2On8Mfx/e/7RQujWYQKu/MsQIX0oaaCOLDljgbxW0yQpB2d3wvIYfhGUFn4QoBikfizAJlwfrsEvgX+g6DYBZYkPxcAJMH9dFwBjHt4JOi1LZHZdgOGAQ8EVfv0/MfMQ1FV6NQDQZHMD0jWm3uBbQiZbVkal6VlQrDt6jjukM1cAYBrv2DNsRW2Ld0LXjJXSUtH0krrpYO4YysFufeBG5D0Ooh7ZDkuMWAb3Eey4sT8QTDCjuD0ReWRuAARRASmdTAN81JgAyY8rWONxI50rJqwJZcKKh91FwLUdsQnYgQVO6jruoEqm8p+j2WQSIKEJZcJl0kUrgREIyHFJyBAxE5jv1XaEmdcPT97EE46jh6wqfyuO2OMnPaPDMRO72lxJM4URmZNRLeMxJkH371rJrBGJgJ5VgePTAR9FjESd7TWMqEIIbNtIxaYLZ6CstEgocEuFEBOfq7/Ad2BEFP+KMk5AAAAAElFTkSuQmCC",
  creeper: "data:image/png;base64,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",
  villager: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAASFBMVEUAAAC+iGy3gnKze2Kja021e2d1Ry8jIyMjGBR3QjUzJBH///8AlhFcQjp/e3dISElMODM9LSmUj4mBfXlUU1NvbWpjYmCQXkMJy9PIAAAAAXRSTlMAQObYZgAAAiJJREFUeNrtlO1u2zAMRXPvtbuPdm5iW9L7v+loioKLLZut5s8G5MCAZMU8IqlAlwZAASQqulxeXkq5nAcUARDF6RdQglO+GEVbeJciEnhEAEOfF8AT4KMCYG9iJ0BDTtfOO1SMaJxqHvegKERsojOpx+fas2hQJwWxdQxCgzgnIEAS8KFKOnoAh/zuVE9z8oRAiua9vklvr9FKiXJ4LIjOFxeptGNoHAsIikDRN0MF/soOgUSKKHIKKFI7l/+VNI7kOKacc0p5o1sAg8nijUNBMr4aH1YIcMQdATYIHAnwpwwI51hAAOPdDOjuI8E4ErzXRAICuAtyjl0aKS0pp5HAaIJUGYyU4JCUBCME+y6bZ7VhWeIYbWYr61q3WAnCCIFYBdM0LUtel2WpAjfMaTTSvOQtflvbJoJcQVEE5YIpZf/IgqdpnqfNYi+zZV3j/XGSAAgStwdQlDBIIjV4DebyOpLlM882S8krcEiAoGionYSkKE1OVJw9PqXWg2UxE4QNOu3GrvUgHip6tlofltXj3999xSbgx8tOVQCBvhaDn8ga8REeTVixIUQCIWh7y38S7fN3CwpiGvztVq4ekdfg9uN6u/7CXYFIoEHw1rjefuO+wACEOpJW6k4OkpMvjwJCBc4Ao1tAchjirzx8TqAiVArAbgGAJlAB1bm7AQwCQCOyQJcAgIZdMHQLKHrtISgD1J0BC4Dm0pbBkydPnvwz/ATPpTJ+4GERxQAAAABJRU5ErkJggg==",
  iron_golem: "data:image/png;base64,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",
  phantom: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAPFBMVEUAAAApL0otP1Y3Q3dDUYpQYaSVjHl5bmCpm4fDuaHc2cAKtAViTUM2RFqmgXl+YnvAnIXVt5QfJT8AAAAJxLggAAAAAXRSTlMAQObYZgAAAfFJREFUeNrtlO2yqjAMRZudtGkVkuJ5/3e9hHOU0cEv7l/WVBywe5lmWtLC5XLR+TO6mfmYvoeIKhE5iAi+RwBULOm47hBAWFlAYGbsEbAEDA6QvuJCBJYcCINupE8ZiQjn85w/nyM//pE+xcOQJQrIkXe3wNPXgJXh1iO7C9Wiar13S/sAV4a5+14BSxP2PnVP+6jt1GqfpqnfPRYGA+4uoA8q6GZ2L1ARBqK38kbQTqdTs7kCu68gCxjRXMcHFUzBgyCzsJtb50+W4Ob3Sygaezx667ydU/4dhAG03mlR+qtAmJfmyrZg4JnR3cdx9NvdOOgwLq1plVmsW588bRGTzTzG9SseebBUIFJKnisws/QSUto6hJJnSp9m/N1Z0MGHdWNfEREulysEEDhtgQpbD1I0HSCiOF3mq4BAo20LGnrv6crPC9Im2rT7KtiY9eYnVLj5OovTCr8WQBFjWK5K80oXgSSJZMSZXgpGJxquw8ebgHPSSMv9q55C8J4fyZJZIy7CoERJI53oqUD1QZCFS5LM83AQSOc8JcJTQb0T5Jy55rDkXByAItKE4Zmg6oNA2pKXLMUdCoBi6FNBjdyNUttCrbXoTPlD9dmOaosAVyJ/M5SCX15tiNbi2Ves/a+1No3/UtV0cHBwcHBw8B/8Az2zHpfIhh06AAAAAElFTkSuQmCC"
};

// All 6 mob geometry definitions (GeckoLib-style box JSON, inline)
const MOBS = [
  {
    name: "Zombie", texKey: "zombie", texW: 64, texH: 64, camDist: 2.8, centerY: 1.0,
    color: "#5a8731",
    bones: [
      {name:"body",pivot:[0,24,0],cubes:[{origin:[-4,12,-2],size:[8,12,4],uv:[16,16]}]},
      {name:"head",parent:"body",pivot:[0,24,0],cubes:[{origin:[-4,24,-4],size:[8,8,8],uv:[0,0]}]},
      {name:"hat",parent:"head",pivot:[0,24,0],cubes:[{origin:[-4,24,-4],size:[8,8,8],uv:[32,0],inflate:0.5}]},
      {name:"leftArm",parent:"body",pivot:[5,22,0],cubes:[{origin:[4,12,-2],size:[4,12,4],uv:[32,48]}]},
      {name:"rightArm",parent:"body",pivot:[-5,22,0],mirror:true,cubes:[{origin:[-8,12,-2],size:[4,12,4],uv:[40,16]}]},
      {name:"leftLeg",parent:"body",pivot:[1.9,12,0],cubes:[{origin:[-0.1,0,-2],size:[4,12,4],uv:[16,48]}]},
      {name:"rightLeg",parent:"body",pivot:[-1.9,12,0],mirror:true,cubes:[{origin:[-3.9,0,-2],size:[4,12,4],uv:[0,16]}]}
    ]
  },
  {
    name: "Skeleton", texKey: "skeleton", texW: 64, texH: 32, camDist: 2.8, centerY: 1.0,
    color: "#c1c1c1",
    bones: [
      {name:"body",pivot:[0,24,0],cubes:[{origin:[-4,12,-2],size:[8,12,4],uv:[16,16]}]},
      {name:"head",parent:"body",pivot:[0,24,0],cubes:[{origin:[-4,24,-4],size:[8,8,8],uv:[0,0]}]},
      {name:"leftArm",parent:"body",pivot:[5,22,0],cubes:[{origin:[4,12,-1],size:[2,12,2],uv:[40,16]}]},
      {name:"rightArm",parent:"body",pivot:[-5,22,0],mirror:true,cubes:[{origin:[-6,12,-1],size:[2,12,2],uv:[40,16]}]},
      {name:"leftLeg",parent:"body",pivot:[1.9,12,0],cubes:[{origin:[-0.1,0,-1],size:[2,12,2],uv:[0,16]}]},
      {name:"rightLeg",parent:"body",pivot:[-1.9,12,0],mirror:true,cubes:[{origin:[-1.9,0,-1],size:[2,12,2],uv:[0,16]}]}
    ]
  },
  {
    name: "Creeper", texKey: "creeper", texW: 64, texH: 32, camDist: 2.5, centerY: 0.8,
    color: "#4aa84a",
    bones: [
      {name:"body",pivot:[0,6,0],cubes:[{origin:[-4,6,-2],size:[8,12,4],uv:[16,16]}]},
      {name:"head",parent:"body",pivot:[0,18,0],cubes:[{origin:[-4,18,-4],size:[8,8,8],uv:[0,0]}]},
      {name:"leg0",parent:"body",pivot:[-2,6,-4],cubes:[{origin:[-4,0,-6],size:[4,6,4],uv:[0,16]}]},
      {name:"leg1",parent:"body",pivot:[2,6,-4],cubes:[{origin:[0,0,-6],size:[4,6,4],uv:[0,16]}]},
      {name:"leg2",parent:"body",pivot:[-2,6,4],cubes:[{origin:[-4,0,2],size:[4,6,4],uv:[0,16]}]},
      {name:"leg3",parent:"body",pivot:[2,6,4],cubes:[{origin:[0,0,2],size:[4,6,4],uv:[0,16]}]}
    ]
  },
  {
    name: "Villager", texKey: "villager", texW: 64, texH: 64, camDist: 2.8, centerY: 1.0,
    color: "#6b4226",
    bones: [
      {name:"body",pivot:[0,24,0],cubes:[{origin:[-4,12,-3],size:[8,12,6],uv:[16,20]}]},
      {name:"head",parent:"body",pivot:[0,24,0],cubes:[{origin:[-4,24,-4],size:[8,10,8],uv:[0,0]}]},
      {name:"nose",parent:"head",pivot:[0,26,0],cubes:[{origin:[-1,23,-6],size:[2,4,2],uv:[24,0],flipEastWestU:true}]},
      {name:"arms",parent:"body",pivot:[0,22,0],rotation:[-42.97,0,0],cubes:[{origin:[-8,15.95,-2],size:[4,8,4],uv:[44,22]},{origin:[4,15.95,-2],size:[4,8,4],uv:[44,22]},{origin:[-4,16,-2],size:[8,4,4],uv:[40,38]}]},
      {name:"leftLeg",parent:"body",pivot:[2,12,0],cubes:[{origin:[0,0,-2],size:[4,12,4],uv:[0,22]}]},
      {name:"rightLeg",parent:"body",pivot:[-2,12,0],mirror:true,cubes:[{origin:[-4,0,-2],size:[4,12,4],uv:[0,22]}]}
    ]
  },
  {
    name: "Iron Golem", texKey: "iron_golem", texW: 128, texH: 128, camDist: 4.2, centerY: 1.3,
    color: "#a3a39e",
    bones: [
      {name:"body",pivot:[0,31,0],cubes:[{origin:[-9,21,-6],size:[18,12,11],uv:[0,40]},{origin:[-4.5,16,-3],size:[9,5,6],uv:[0,70]}]},
      {name:"head",parent:"body",pivot:[0,31,-2],cubes:[{origin:[-4,33,-7],size:[8,10,8],uv:[0,0]}]},
      {name:"nose",parent:"head",pivot:[0,34,-8],cubes:[{origin:[-1,33.5,-9.5],size:[2,4,2],uv:[24,0],flipEastWestU:true}]},
      {name:"leftArm",parent:"body",pivot:[0,31,0],cubes:[{origin:[9,3.5,-3],size:[4,30,6],uv:[60,21]}]},
      {name:"rightArm",parent:"body",pivot:[0,31,0],cubes:[{origin:[-13,3.5,-3],size:[4,30,6],uv:[60,58]}]},
      {name:"leftLeg",parent:"body",pivot:[5,13,0],cubes:[{origin:[1.5,0,-3],size:[6,16,5],uv:[37,0]}]},
      {name:"rightLeg",parent:"body",pivot:[-4,13,0],cubes:[{origin:[-7.5,0,-3],size:[6,16,5],uv:[60,0]}]}
    ]
  },
  {
    name: "Phantom", texKey: "phantom", texW: 64, texH: 64, camDist: 3.5, centerY: 1.5,
    color: "#3b4152",
    bones: [
      {name:"body",pivot:[0,24,0],cubes:[{origin:[-3,23,-8],size:[5,3,9],uv:[0,8]}]},
      {name:"head",parent:"body",pivot:[0,23,-7],cubes:[{origin:[-4,22,-12],size:[7,3,5],uv:[0,0]}]},
      {name:"tail_base",parent:"body",pivot:[0,24,1],cubes:[{origin:[-2,24,1],size:[3,2,6],uv:[3,20]}]},
      {name:"tail_tip",parent:"tail_base",pivot:[0,24,7],cubes:[{origin:[-1,24.5,7],size:[1,1,6],uv:[4,29]}]},
      {name:"left_wing",parent:"body",pivot:[2,24,-8],cubes:[{origin:[2,24,-8],size:[6,2,9],uv:[23,12]}]},
      {name:"left_wing_tip",parent:"left_wing",pivot:[8,24,-8],cubes:[{origin:[8,24.5,-8],size:[13,1,9],uv:[16,24]}]},
      {name:"right_wing",parent:"body",pivot:[-3,24,-8],cubes:[{origin:[-9,24,-8],size:[6,2,9],uv:[23,12],mirror:true}]},
      {name:"right_wing_tip",parent:"right_wing",pivot:[-9,24,-8],cubes:[{origin:[-22,24.5,-8],size:[13,1,9],uv:[16,24],mirror:true}]}
    ]
  }
];

// Java mob box UV unwrap — matches base_models/mob_preview.html (entity +Z back, viewer faces -Z)
// flipEastWestU: swap U on ±X faces (fixes 2×4×2 nose cubes that map mirrored on lateral quads)
function buildBedrockCube(origin, size, uvOrigin, texW, texH, inflate = 0, opts = {}) {
  const flipEW = opts.flipEastWestU === true;
  const mir = opts.mirror === true;
  const [ox, oy, oz] = origin;
  const [w, h, d] = size;
  const [uvU, uvV] = uvOrigin;
  const inf = inflate || 0;
  const s = 1 / 16;

  const x0 = (ox - inf) * s, y0 = (oy - inf) * s, z0 = (oz - inf) * s;
  const x1 = (ox + w + inf) * s, y1 = (oy + h + inf) * s, z1 = (oz + d + inf) * s;

  const geometry = new THREE.BufferGeometry();
  const vertices = [];
  const uvs = [];
  const normals = [];

  function addFace(v0, v1, v2, v3, normal, fuv, fw, fh, flipU = false) {
    vertices.push(...v0, ...v1, ...v2, ...v0, ...v2, ...v3);
    for (let i = 0; i < 6; i++) normals.push(...normal);

    let u0n = fuv[0] / texW;
    let u1n = (fuv[0] + fw) / texW;
    if (flipU) {
      const t = u0n;
      u0n = u1n;
      u1n = t;
    }
    const v0n = 1 - (fuv[1] + fh) / texH;
    const v1n = 1 - fuv[1] / texH;

    uvs.push(u0n, v0n, u1n, v0n, u1n, v1n, u0n, v0n, u1n, v1n, u0n, v1n);
  }

  // +Z plane = entity back; -Z = entity front (see UV_MAPPING_KNOWLEDGE_BASE.md)
  addFace([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], [uvU + 2 * d + w, uvV + d], w, h, mir);
  addFace([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], [uvU + d, uvV + d], w, h, mir);
  addFace([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], [uvU + d, uvV], w, d, mir);
  addFace([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0], [uvU + d + w, uvV], w, d, mir);
  addFace([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], [uvU + d + w, uvV + d], d, h, mir !== flipEW);
  addFace([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], [uvU, uvV + d], d, h, mir !== flipEW);

  geometry.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
  geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geometry.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));
  return geometry;
}

// Mirror limb: reflect cube X in model space across vertical plane x = pivotX (blocks).
// Do not use group.scale.x = -1 — it inverts winding and breaks Lambert culling.
function mirrorGeometryXAroundPivot(geometry, pivotXBlocks, s) {
  const planeX = pivotXBlocks * s;
  const pos = geometry.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    pos.setX(i, 2 * planeX - pos.getX(i));
  }
  pos.needsUpdate = true;
  geometry.computeVertexNormals();
}

function boneDepth(bone, byName) {
  if (!bone.parent || !byName[bone.parent]) return 0;
  return 1 + boneDepth(byName[bone.parent], byName);
}

function sortBonesByDepth(bones) {
  const byName = Object.fromEntries(bones.map((b) => [b.name, b]));
  return [...bones].sort((a, b) => boneDepth(a, byName) - boneDepth(b, byName));
}

/** Depth bias + draw order so overlapping cubes (phantom head/body) don’t z-fight. */
function boneDepthBias(texKey, boneName) {
  const n = boneName.toLowerCase();
  if (texKey === "phantom") {
    if (n === "body") return { factor: 2, units: 2, order: 0 };
    if (n === "head") return { factor: -4, units: -4, order: 10 };
    if (n.includes("wing") || n.startsWith("tail")) return { factor: -1, units: -1, order: 4 };
  }
  if (n === "body") return { factor: 1, units: 1, order: 0 };
  if (n === "head" || n === "hat") return { factor: -1, units: -1, order: 2 };
  if (n === "nose") return { factor: -2, units: -2, order: 5 };
  if (n.includes("leg")) return { factor: 0, units: 0, order: 3 };
  return { factor: -2, units: -2, order: 1 };
}

// Build full mob model from bone definitions
// Pivots are in model space; child bone groups must use (childPivot - parentPivot) as local
// position so parts don't double-translate. Cube geometry stays in model space; mesh offset -pivot
// makes the bone pivot the local origin.
function buildMobModel(mobDef, texture) {
  const { bones, texW, texH, texKey } = mobDef;
  const baseMaterial = new THREE.MeshLambertMaterial({
    map: texture, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide
  });

  const sorted = sortBonesByDepth(bones);
  const pivotByName = Object.fromEntries(bones.map((b) => [b.name, b.pivot]));
  const boneGroups = {};
  const root = new THREE.Group();
  const s = 1 / 16;
  const tk = texKey || "";

  sorted.forEach((bone) => {
    const group = new THREE.Group();
    const [px, py, pz] = bone.pivot;
    const bias = boneDepthBias(tk, bone.name);

    if (bone.parent && pivotByName[bone.parent]) {
      const [ppx, ppy, ppz] = pivotByName[bone.parent];
      group.position.set((px - ppx) * s, (py - ppy) * s, (pz - ppz) * s);
    } else {
      group.position.set(px * s, py * s, pz * s);
    }

    if (bone.rotation) {
      const [rx, ry, rz] = bone.rotation;
      group.rotation.set(rx * Math.PI / 180, ry * Math.PI / 180, rz * Math.PI / 180);
    }

    bone.cubes.forEach((cube) => {
      const geo = buildBedrockCube(cube.origin, cube.size, cube.uv, texW, texH, cube.inflate ?? 0, {
        flipEastWestU: cube.flipEastWestU === true,
        mirror: bone.mirror === true || cube.mirror === true
      });
      const mat = baseMaterial.clone();
      mat.polygonOffset = true;
      mat.polygonOffsetFactor = bias.factor;
      mat.polygonOffsetUnits = bias.units;
      const mesh = new THREE.Mesh(geo, mat);
      mesh.renderOrder = bias.order;
      mesh.position.set(-px * s, -py * s, -pz * s);
      group.add(mesh);
    });

    boneGroups[bone.name] = group;

    if (bone.parent && boneGroups[bone.parent]) {
      boneGroups[bone.parent].add(group);
    } else {
      root.add(group);
    }
  });

  return root;
}

// Single mob viewport component
function MobViewport({ mob, index }) {
  const containerRef = useRef(null);
  const rotYRef = useRef(0);
  const rotXRef = useRef(mob.texKey === "phantom" ? 0.32 : 0.06);
  const draggingRef = useRef(false);
  const lastMouseRef = useRef({ x: 0, y: 0 });
  const zoomRef = useRef(1);
  const baseDistRef = useRef(mob.camDist);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let disposed = false;
    let animId = 0;
    const lookY = { current: 0 };

    const w = container.clientWidth;
    const h = container.clientHeight;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#111113");

    const camera = new THREE.PerspectiveCamera(45, w / h, 0.01, 200);
    camera.position.set(0, 0, mob.camDist);
    camera.lookAt(0, 0, 0);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    scene.add(new THREE.AmbientLight(0xffffff, 0.65));
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(4, 8, 5);
    scene.add(dirLight);
    const fillLight = new THREE.DirectionalLight(0xffffff, 0.2);
    fillLight.position.set(-2, -3, -1);
    scene.add(fillLight);

    const grid = new THREE.GridHelper(6, 12, 0x1a2233, 0x131a24);
    grid.position.y = -0.02;
    scene.add(grid);

    const onMouseDown = (e) => {
      draggingRef.current = true;
      lastMouseRef.current = { x: e.clientX, y: e.clientY };
    };
    const onMouseMove = (e) => {
      if (!draggingRef.current) return;
      const dx = e.clientX - lastMouseRef.current.x;
      const dy = e.clientY - lastMouseRef.current.y;
      rotYRef.current += dx * 0.008;
      rotXRef.current += dy * 0.005;
      rotXRef.current = Math.max(-1.2, Math.min(1.2, rotXRef.current));
      lastMouseRef.current = { x: e.clientX, y: e.clientY };
    };
    const onMouseUp = () => { draggingRef.current = false; };
    const onWheel = (e) => {
      e.preventDefault();
      const base = baseDistRef.current;
      zoomRef.current += e.deltaY * 0.004;
      zoomRef.current = Math.max(base * 0.45, Math.min(base * 3.2, zoomRef.current));
    };

    renderer.domElement.addEventListener("mousedown", onMouseDown);
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);
    renderer.domElement.addEventListener("wheel", onWheel, { passive: false });

    let model = null;
    let loadedTex = null;
    const loader = new THREE.TextureLoader();
    const textureSrc = TEXTURES[mob.texKey];
    loader.load(
      textureSrc,
      (tex) => {
        if (disposed) {
          tex.dispose();
          return;
        }
        loadedTex = tex;
        tex.magFilter = THREE.NearestFilter;
        tex.minFilter = THREE.NearestFilter;
        tex.encoding = THREE.sRGBEncoding;

        model = buildMobModel(mob, tex);
        scene.add(model);

        const box = new THREE.Box3().setFromObject(model);
        const center = new THREE.Vector3();
        const size = new THREE.Vector3();
        box.getCenter(center);
        box.getSize(size);
        const maxDim = Math.max(size.x, size.y, size.z, 0.35);
        lookY.current = -maxDim * 0.12;
        model.position.sub(center);
        const baseDist = Math.max(maxDim * 2.4, mob.camDist * 0.85);
        baseDistRef.current = baseDist;
        zoomRef.current = baseDist;
        camera.position.set(0, maxDim * 0.12, baseDist);
        camera.lookAt(0, lookY.current, 0);

        const animate = () => {
          animId = requestAnimationFrame(animate);
          if (!draggingRef.current) {
            rotYRef.current += 0.004;
          }
          model.rotation.y = rotYRef.current;
          model.rotation.x = rotXRef.current;
          const z = zoomRef.current;
          const elev = z * 0.08;
          camera.position.set(0, elev, z);
          camera.lookAt(0, lookY.current, 0);
          renderer.render(scene, camera);
        };
        animate();
      },
      undefined,
      () => {
        if (!disposed) console.warn("Texture load failed:", textureSrc);
      }
    );

    return () => {
      disposed = true;
      cancelAnimationFrame(animId);
      renderer.domElement.removeEventListener("mousedown", onMouseDown);
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseup", onMouseUp);
      renderer.domElement.removeEventListener("wheel", onWheel);
      if (container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
      if (model) {
        model.traverse((o) => {
          if (o.geometry) o.geometry.dispose();
          if (o.material) {
            o.material.map = null;
            o.material.dispose();
          }
        });
        scene.remove(model);
      }
      if (loadedTex) loadedTex.dispose();
      renderer.dispose();
    };
  }, [mob.name, mob.texKey]);

  return (
    <div style={{ background: "#18181b", borderRadius: 12, overflow: "hidden", border: "1px solid #27272a" }}>
      <div ref={containerRef} style={{ width: "100%", height: 320, cursor: "grab" }} />
      <div style={{ padding: "12px 16px", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div>
          <div style={{ color: "#fafafa", fontSize: 14, fontWeight: 600 }}>{mob.name}</div>
          <div style={{ color: "#71717a", fontSize: 11, marginTop: 2 }}>
            {mob.bones.length} bones · {mob.texW}×{mob.texH}px
          </div>
        </div>
        <div style={{
          background: mob.color, width: 10, height: 10, borderRadius: 3,
          border: "1px solid rgba(255,255,255,0.15)"
        }} />
      </div>
    </div>
  );
}

// Main gallery
export default function MobGallery3D() {
  return (
    <div style={{
      background: "#09090b", minHeight: "100vh", padding: "32px 24px",
      fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
    }}>
      <div style={{ maxWidth: 1100, margin: "0 auto" }}>
        <div style={{ textAlign: "center", marginBottom: 32 }}>
          <h1 style={{ color: "#fafafa", fontSize: 28, fontWeight: 300, letterSpacing: "-0.02em", margin: 0 }}>
            Base Model Library
          </h1>
          <p style={{ color: "#71717a", fontSize: 13, marginTop: 8 }}>
            6 vanilla Java mobs · GeckoLib-style geometry · click-drag to orbit · scroll to zoom
          </p>
        </div>
        <div style={{
          display: "grid", gridTemplateColumns: "repeat(3, 1fr)",
          gap: 16
        }}>
          {MOBS.map((mob, i) => (
            <MobViewport key={mob.name} mob={mob} index={i} />
          ))}
        </div>
      </div>
    </div>
  );
}
