import * as THREE from 'three';
import { InstancedScatter } from '../props/InstancedScatter';
import { ProceduralGrass } from '../props/ProceduralGrass';
import { TreeSystem } from '../props/TreeSystem';
import { BackgroundLife } from '../props/BackgroundLife';
import { CharacterRig } from '../characters/CharacterRig';

export class SceneManager {
  private _scene: THREE.Scene;
  private _renderer: THREE.WebGLRenderer;
  private _objects: Map<string, THREE.Object3D> = new Map();
  private _instancedSystems: InstancedScatter[] = [];
  private _grass?: ProceduralGrass;
  private _trees?: TreeSystem;
  private _backgroundLife?: BackgroundLife;
  private _character?: CharacterRig;

  constructor(scene: THREE.Scene, renderer: THREE.WebGLRenderer) {
    this._scene = scene;
    this._renderer = renderer;
  }

  async buildWorld(): Promise<void> {
    this._setupLighting();
    this._setupGround();
    this._buildStructures();
    this._buildWell();
    this._buildTower();
    this._buildBeds();
    this._buildBikeAndPump();
    this._setupInstancedSystems();
    this._setupBackgroundLife();
    this._setupCharacter();
  }

  private _setupLighting(): void {
    const hemi = new THREE.HemisphereLight(0xbfe3ff, 0x6a9a4a, 0.85);
    this._scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff2d8, 2.4);
    sun.position.set(9, 12, 6);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -14;
    sun.shadow.camera.right = 14;
    sun.shadow.camera.top = 14;
    sun.shadow.camera.bottom = -14;
    sun.shadow.camera.far = 40;
    sun.shadow.bias = -0.0004;
    sun.shadow.normalBias = 0.03;
    this._scene.add(sun);

    // Gobo texture for dappled light
    const goboTexture = this._createGoboTexture();
    sun.shadow.texture = goboTexture;
    (sun as any).goboTexture = goboTexture;

    const rim = new THREE.DirectionalLight(0xffd9a0, 0.5);
    rim.position.set(-8, 4, -6);
    this._scene.add(rim);

    this._objects.set('sun', sun);
    this._objects.set('rim', rim);
  }

  private _createGoboTexture(): THREE.Texture {
    const size = 512;
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = size;
    const ctx = canvas.getContext('2d')!;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, size, size);
    ctx.fillStyle = '#fff';
    for (let i = 0; i < 120; i++) {
      const x = Math.random() * size;
      const y = Math.random() * size;
      const r = Math.random() * 8 + 4;
      ctx.globalAlpha = Math.random() * 0.6 + 0.2;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    return tex;
  }

  private _setupGround(): void {
    const groundGeo = new THREE.CircleGeometry(38, 64);
    const groundMat = new THREE.MeshStandardMaterial({
      color: 0x7ec850, roughness: 0.95, metalness: 0,
      flatShading: true
    });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    this._scene.add(ground);
    this._objects.set('ground', ground);

    // Path
    const pathGeo = new THREE.BoxGeometry(1.3, 0.04, 9);
    const pathMat = new THREE.MeshStandardMaterial({ color: 0xd9cdb8, roughness: 1, flatShading: true });
    const path = new THREE.Mesh(pathGeo, pathMat);
    path.position.set(0.4, 0.02, 5.6);
    path.receiveShadow = true;
    this._scene.add(path);
  }

  private _buildStructures(): void {
    // House
    const house = new THREE.Group();
    const wallMat = new THREE.MeshStandardMaterial({ color: 0xf3e9d6, roughness: 0.9, flatShading: true });
    const roofMat = new THREE.MeshStandardMaterial({ color: 0xd84343, roughness: 0.8, flatShading: true });
    const winMat = new THREE.MeshStandardMaterial({ color: 0x7ecbe8, emissive: 0x2a5a72, emissiveIntensity: 0.6, flatShading: true });

    const walls = new THREE.Mesh(new THREE.BoxGeometry(3.4, 2.0, 2.6), wallMat);
    walls.position.y = 1.0; walls.castShadow = true; walls.receiveShadow = true; house.add(walls);

    const roof = new THREE.Mesh(new THREE.ConeGeometry(2.75, 1.15, 4), roofMat);
    roof.position.y = 2.55; roof.rotation.y = Math.PI / 4; roof.castShadow = true; house.add(roof);

    const win1 = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.85), winMat);
    win1.position.set(-0.85, 1.15, 1.33); win1.rotation.y = Math.PI; house.add(win1);

    const win2 = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.85), winMat);
    win2.position.set(0.85, 1.15, 1.33); house.add(win2);

    const door = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 1.5), new THREE.MeshStandardMaterial({ color: 0x5d4037, flatShading: true }));
    door.position.set(0, 0.75, 1.33); house.add(door);

    house.position.set(-3.4, 0, 8.6);
    house.rotation.y = 0.5;
    this._scene.add(house);
    this._objects.set('house', house);

    // Garage
    const garage = new THREE.Group();
    const gWall = new THREE.Mesh(new THREE.BoxGeometry(3.2, 1.9, 2.4), new THREE.MeshStandardMaterial({ color: 0xcfd8dc, flatShading: true }));
    gWall.position.y = 0.95; garage.add(gWall);

    const gDoor = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.25), new THREE.MeshStandardMaterial({ color: 0x455a64, flatShading: true }));
    gDoor.position.set(0, 0.65, -1.24); garage.add(gDoor);

    garage.position.set(4.6, 0, 8.2);
    garage.rotation.y = -0.45;
    this._scene.add(garage);
    this._objects.set('garage', garage);

    // Fence
    this._buildFence(-9, 4.5, -9, -4);
    this._buildFence(-9, -4.5, -2, -4.5);
    this._buildFence(9, 4.5, 9, -4);
  }

  private _buildFence(x0: number, z0: number, x1: number, z1: number): void {
    const mat = new THREE.MeshStandardMaterial({ color: 0x5d4037, flatShading: true });
    const n = Math.round(Math.hypot(x1 - x0, z1 - z0) / 0.9);
    for (let i = 0; i <= n; i++) {
      const t = i / n;
      const x = x0 + (x1 - x0) * t;
      const z = z0 + (z1 - z0) * t;
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.75, 0.07), mat);
      post.position.set(x, 0.375, z);
      post.castShadow = true;
      this._scene.add(post);
    }
    const len = Math.hypot(x1 - x0, z1 - z0);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(len, 0.07, 0.05), mat);
    rail.position.set((x0 + x1) / 2, 0.58, (z0 + z1) / 2);
    rail.castShadow = true;
    this._scene.add(rail);
    const rail2 = rail.clone();
    rail2.position.y = 0.28;
    this._scene.add(rail2);
  }

  private _buildWell(): void {
    const well = new THREE.Group();
    const stoneMat = new THREE.MeshStandardMaterial({ color: 0xbdb8ae, roughness: 0.9, flatShading: true });
    const woodMat = new THREE.MeshStandardMaterial({ color: 0x5d4037, flatShading: true });

    const wall = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.62, 24), stoneMat);
    wall.position.y = 0.31; wall.castShadow = true; well.add(wall);

    const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.48, 0.64, 24), new THREE.MeshStandardMaterial({ color: 0x212121 }));
    hole.position.y = 0.30; well.add(hole);

    const water = new THREE.Mesh(new THREE.CylinderGeometry(0.47, 0.47, 0.06, 24), new THREE.MeshStandardMaterial({ color: 0x29b6f6, roughness: 0.15, flatShading: true }));
    water.position.y = 0.14; well.add(water);

    const lip = new THREE.Mesh(new THREE.CylinderGeometry(0.70, 0.72, 0.07, 24), new THREE.MeshStandardMaterial({ color: 0xcfc9bd, flatShading: true }));
    lip.position.y = 0.66; well.add(lip);

    // Posts
    [-0.62, 0.62].forEach(x => {
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1.9, 8), woodMat);
      post.position.set(x, 1.55, 0); post.castShadow = true; well.add(post);
    });

    const beam = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.07, 0.09), woodMat);
    beam.position.y = 1.86; well.add(beam);

    const roof = new THREE.Mesh(new THREE.ConeGeometry(1.05, 0.55, 4), new THREE.MeshStandardMaterial({ color: 0x5c8a8a, flatShading: true }));
    roof.position.y = 2.85; roof.rotation.y = Math.PI / 4; roof.castShadow = true; well.add(roof);

    well.position.set(3.1, 0, 5.2);
    this._scene.add(well);
    this._objects.set('well', well);
  }

  private _buildTower(): void {
    const tower = new THREE.Group();
    const woodMat = new THREE.MeshStandardMaterial({ color: 0x5d4037, flatShading: true });
    const tankMat = new THREE.MeshStandardMaterial({ color: 0x1e88e5, roughness: 0.45, flatShading: true });
    const waterMat = new THREE.MeshStandardMaterial({ color: 0x4fc3f7, roughness: 0.15, opacity: 0.9, transparent: true, flatShading: true });
    const h = 2.6;

    // Legs
    [[0.45, 0.45], [-0.45, 0.45], [0.45, -0.45], [-0.45, -0.45]].forEach(([lx, lz]) => {
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, h + 0.2, 8), woodMat);
      leg.position.set(lx * 0.35, (h + 0.2) / 2 - 0.1, lz * 0.35);
      leg.rotation.z = -lx * 0.28;
      leg.rotation.x = lz * 0.28;
      leg.castShadow = true;
      tower.add(leg);
    });

    const deck = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.07, 1.15), woodMat);
    deck.position.y = h; deck.castShadow = true; tower.add(deck);

    // Ladder
    for (let k = 0; k < 6; k++) {
      const step = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.035, 0.05), woodMat);
      step.position.set(0, 0.35 + k * 0.42, 0.55);
      tower.add(step);
    }

    // Rails
    [-0.2, 0.2].forEach(x => {
      const rail = new THREE.Mesh(new THREE.BoxGeometry(0.04, h + 0.2, 0.04), woodMat);
      rail.position.set(x, (h + 0.2) / 2, 0.58);
      tower.add(rail);
    });

    // Tank
    const tank = new THREE.Group();
    tank.position.y = h + 0.05;

    const tankBody = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.85, 24), tankMat);
    tankBody.position.y = 0.425; tankBody.castShadow = true; tank.add(tankBody);

    const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.47, 0.47, 0.05, 24), new THREE.MeshStandardMaterial({ color: 0xe3f2fd, flatShading: true }));
    lid.position.y = 0.87; tank.add(lid);

    const tankWater = new THREE.Mesh(new THREE.CylinderGeometry(0.415, 0.415, 0.8, 24), waterMat);
    tankWater.scale.y = 0.02;
    tankWater.position.y = 0.025;
    tankWater.castShadow = true;
    tank.add(tankWater);
    this._objects.set('tankWater', tankWater);

    // Tap
    const tap = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.13, 8), new THREE.MeshStandardMaterial({ color: 0xb0bec5, metalness: 0.8, roughness: 0.25 }));
    tap.position.set(0, 0.14, -0.5);
    tap.rotation.x = Math.PI / 2;
    tank.add(tap);

    tower.add(tank);
    this._objects.set('tower', tower);
    this._objects.set('tank', tank);

    tower.position.set(-2.6, 0, 4.6);
    this._scene.add(tower);
  }

  private _buildBeds(): void {
    const soilMat = new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.95, flatShading: true });
    const soilTopMat = new THREE.MeshStandardMaterial({ color: 0xa06a3e, roughness: 0.9, flatShading: true });
    const leafMat = new THREE.MeshStandardMaterial({ color: 0x4caf50, roughness: 0.85, flatShading: true });
    const leaf2Mat = new THREE.MeshStandardMaterial({ color: 0x66bb6a, roughness: 0.85, flatShading: true });
    const wiltMat = new THREE.MeshStandardMaterial({ color: 0xb8a23a, roughness: 0.9, flatShading: true });
    const wilt2Mat = new THREE.MeshStandardMaterial({ color: 0xc9b04a, roughness: 0.9, flatShading: true });

    const positions = [[2.2, 1.2, false], [2.2, 2.6, true], [2.2, 4.0, true], [2.2, 5.4, false]];

    positions.forEach(([x, z, wilted], idx) => {
      const bed = new THREE.Group();
      bed.position.set(x, 0, z);

      const mound = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.22, 0.66), soilMat);
      mound.position.y = 0.11; mound.receiveShadow = true; bed.add(mound);

      const top = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.04, 0.56), soilTopMat);
      top.position.y = 0.235; top.receiveShadow = true; bed.add(top);

      for (let r = 0; r < 3; r++) {
        for (let k = 0; k < 7; k++) {
          const px = -0.78 + k * 0.26 + (Math.random() - 0.5) * 0.05;
          const pz = -0.18 + r * 0.18;
          const plant = new THREE.Group();
          plant.position.set(px, 0.24, pz);

          const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.02, 0.16, 6), new THREE.MeshStandardMaterial({ color: 0x5d8a3a, flatShading: true }));
          stem.position.y = 0.08; plant.add(stem);

          const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.055, 7, 7), wilted ? wiltMat : leafMat);
          leaf.position.set(0, 0.19, 0);
          leaf.scale.set(1, 1.35, 0.6);
          leaf.castShadow = true;
          plant.add(leaf);

          if (wilted) {
            plant.rotation.z = (Math.random() < 0.5 ? 1 : -1) * (0.7 + Math.random() * 0.4);
            leaf.material = wiltMat;
          }
          bed.add(plant);
        }
      }
      bed.traverse(o => { if (o instanceof THREE.Mesh) o.castShadow = true; });
      this._scene.add(bed);
      this._objects.set(`bed${idx}`, bed);
    });
  }

  private _buildBikeAndPump(): void {
    const rig = new THREE.Group();
    rig.position.set(0.4, 0, 0);
    this._scene.add(rig);
    this._objects.set('rig', rig);

    const frameMat = new THREE.MeshStandardMaterial({ color: 0xe53935, roughness: 0.35, flatShading: true });
    const tireMat = new THREE.MeshStandardMaterial({ color: 0x37474f, roughness: 0.95, flatShading: true });
    const metalMat = new THREE.MeshStandardMaterial({ color: 0xb0bec5, metalness: 0.7, roughness: 0.3, flatShading: true });

    // Wheels
    const W_R = 0.42;
    const wheelF = new THREE.Group();
    const wheelB = new THREE.Group();

    [wheelF, wheelB].forEach((w, i) => {
      w.position.set(i === 0 ? 0.95 : -0.95, 0, 0);
      const tire = new THREE.Mesh(new THREE.TorusGeometry(W_R, 0.055, 10, 24), tireMat);
      tire.rotation.x = Math.PI / 2;
      tire.castShadow = true;
      w.add(tire);

      const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.09, 10), metalMat);
      hub.rotation.x = Math.PI / 2; hub.castShadow = true; w.add(hub);

      const spokes = new THREE.Group();
      for (let s = 0; s < 8; s++) {
        const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.016, W_R * 2 - 0.06, 0.016), metalMat);
        spoke.rotation.z = s * Math.PI / 8;
        spokes.add(spoke);
      }
      w.add(spokes);
      rig.add(w);
    });
    this._objects.set('wheelF', wheelF);
    this._objects.set('wheelB', wheelB);

    // Frame tubes
    const tube = (a: THREE.Vector3, b: THREE.Vector3, r = 0.035) => {
      const d = new THREE.Vector3().subVectors(b, a);
      const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 8), frameMat);
      m.position.copy(a).addScaledVector(d, 0.5);
      m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
      m.castShadow = true;
      rig.add(m);
    };

    tube(new THREE.Vector3(0.95, 0, 0), new THREE.Vector3(0.28, 0.5, 0));
    tube(new THREE.Vector3(0.28, 0.5, 0), new THREE.Vector3(-0.35, 0.52, 0));
    tube(new THREE.Vector3(0.28, 0.5, 0), new THREE.Vector3(-0.05, 0.12, 0));
    tube(new THREE.Vector3(-0.05, 0.12, 0), new THREE.Vector3(-0.95, 0, 0));
    tube(new THREE.Vector3(-0.05, 0.12, 0), new THREE.Vector3(-0.35, 0.52, 0));

    // Stand + pump
    const standMat = new THREE.MeshStandardMaterial({ color: 0x546e7a, metalness: 0.5, roughness: 0.5, flatShading: true });
    const pumpMat = new THREE.MeshStandardMaterial({ color: 0x37474f, roughness: 0.5, metalness: 0.3, flatShading: true });

    const stand = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.06, 0.34), standMat);
    stand.position.set(-0.95, 0.28, 0); stand.castShadow = true; rig.add(stand);

    const pumpBody = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.5, 14), pumpMat);
    pumpBody.position.set(-1.5, 0.85, 0); pumpBody.castShadow = true; rig.add(pumpBody);

    const piston = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.34, 8), metalMat);
    piston.position.set(-1.5, 1.2, 0); piston.castShadow = true; rig.add(piston);
    this._objects.set('piston', piston);

    const pistonTop = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.04, 0.16), new THREE.MeshStandardMaterial({ color: 0xffd54f, flatShading: true }));
    pistonTop.position.set(-1.5, 1.38, 0); rig.add(pistonTop);

    // Suction pipe
    const suction = new THREE.Group();
    rig.add(suction);
    const glassMat = new THREE.MeshStandardMaterial({ color: 0xdff3fb, roughness: 0.1, opacity: 0.45, transparent: true, flatShading: true });
    const pipeGlass = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 1.35, 12), glassMat);
    pipeGlass.position.set(-1.2, 0.72, 0.35); pipeGlass.castShadow = true; suction.add(pipeGlass);

    const waterMat = new THREE.MeshStandardMaterial({ color: 0x4fc3f7, roughness: 0.2, opacity: 0.8, transparent: true, flatShading: true });
    const suckWater = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 1.0, 10), waterMat);
    suckWater.scale.y = 0.15;
    suckWater.position.set(-1.2, 0.2, 0.35);
    suckWater.castShadow = true;
    suction.add(suckWater);
    this._objects.set('suckWater', suckWater);

    const valve = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 10), new THREE.MeshStandardMaterial({ color: 0xffd54f, roughness: 0.4, flatShading: true }));
    valve.position.set(-1.2, 0.12, 0.35); valve.castShadow = true; suction.add(valve);
    this._objects.set('valve', valve);

    // Hose to well
    const hoseMat = new THREE.MeshStandardMaterial({ color: 0x1565c0, roughness: 0.6, flatShading: true });
    const a = new THREE.Vector3(-1.2 + 0.4, 0.05, 0.35);
    const b = new THREE.Vector3(3.1 - 0.55, 0.05, 5.2 - 0.35);
    const d = new THREE.Vector3().subVectors(b, a);
    const hose = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, d.length(), 10), hoseMat);
    hose.position.copy(a).addScaledVector(d, 0.5);
    hose.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
    hose.castShadow = true;
    this._scene.add(hose);
  }

  private _setupInstancedSystems(): void {
    // Grass scattering
    this._grass = new ProceduralGrass(this._scene, { count: 8000, area: 40 });
    this._grass.build();

    // Rock scattering
    const rocks = new InstancedScatter(this._scene, {
      count: 300,
      area: 40,
      scaleRange: [0.08, 0.25],
      heightOffset: 0.02,
      material: new THREE.MeshStandardMaterial({ color: 0x7d7d7d, roughness: 0.95, flatShading: true })
    });
    rocks.build('rock');
    this._instancedSystems.push(rocks);
  }

  private _setupBackgroundLife(): void {
    this._backgroundLife = new BackgroundLife(this._scene);
    this._backgroundLife.spawnBirds(4);
    this._backgroundLife.spawnClouds(6);
    this._backgroundLife.spawnButterflies(5);
  }

  private _setupCharacter(): void {
    this._character = new CharacterRig(this._scene);
    this._character.build();
    this._character.position.set(0.4 - 0.05, 0, -0.62);
  }

  update(elapsed: number, delta: number): void {
    this._instancedSystems.forEach(sys => sys.update(elapsed, delta));
    this._grass?.update(elapsed, delta);
    this._backgroundLife?.update(elapsed, delta);
    this._character?.update(elapsed, delta);

    // Animate piston
    const piston = this._objects.get('piston');
    const suckWater = this._objects.get('suckWater');
    const valve = this._objects.get('valve');
    if (piston) {
      const w = elapsed * 3.2;
      piston.position.y = 1.05 + 0.28 * (0.5 + 0.5 * Math.sin(w * 1.1));
    }
    if (suckWater) {
      const w = elapsed * 3.2;
      const sw = 0.12 + 0.88 * Math.min(elapsed / 26, 1) * (0.75 + 0.25 * Math.sin(w * 1.1));
      suckWater.scale.y = Math.max(0.05, sw);
      suckWater.position.y = 0.2 + (suckWater.scale.y - 1) * 0.5;
    }
    if (valve) {
      const w = elapsed * 3.2;
      valve.position.y = 0.12 + 0.025 * Math.abs(Math.sin(w * 1.1));
    }

    // Wheels
    const wheelF = this._objects.get('wheelF');
    const wheelB = this._objects.get('wheelB');
    if (wheelF) wheelF.rotation.z = -elapsed * 3.2;
    if (wheelB) wheelB.rotation.z = -elapsed * 3.2;
  }

  getObject(name: string): THREE.Object3D | undefined { return this._objects.get(name); }
  getScene(): THREE.Scene { return this._scene; }

  dispose(): void {
    this._instancedSystems.forEach(s => s.dispose());
    this._grass?.dispose();
    this._backgroundLife?.dispose();
    this._character?.dispose();
    this._objects.forEach(obj => {
      if (obj instanceof THREE.Mesh) {
        obj.geometry.dispose();
        if (Array.isArray(obj.material)) obj.material.forEach(m => m.dispose());
        else obj.material.dispose();
      }
    });
  }
}