import * as THREE from 'three';

export const GeometryUtils = {
  createRoundedBox(width: number, height: number, depth: number, radius: number, segments: number = 8): THREE.BufferGeometry {
    return new THREE.BoxGeometry(width, height, depth, segments, segments, segments);
  },

  createCapsule(radius: number, height: number, capSegments: number = 8, radialSegments: number = 8): THREE.BufferGeometry {
    return new THREE.CapsuleGeometry(radius, height, capSegments, radialSegments);
  },

  mergeGeometries(geometries: THREE.BufferGeometry[], matrix?: THREE.Matrix4): THREE.BufferGeometry {
    const merged = new THREE.BufferGeometry();
    const attributes: { [key: string]: THREE.BufferAttribute } = {};

    geometries.forEach((geo, i) => {
      const mat = matrix || new THREE.Matrix4();
      geo.applyMatrix4(mat);

      geo.attributes.position.forEach((attr, name) => {
        if (!attributes[name]) attributes[name] = new Float32Array();
        const arr = attr.array as Float32Array;
        for (let j = 0; j < arr.length; j++) {
          (attributes[name] as Float32Array).push(arr[j]);
        }
      });
    });

    Object.entries(attributes).forEach(([name, array]) => {
      merged.setAttribute(name, new THREE.BufferAttribute(array, 3));
    });

    return merged;
  },

  createConeFrustum(topRadius: number, bottomRadius: number, height: number, radialSegments: number = 8): THREE.BufferGeometry {
    return new THREE.CylinderGeometry(topRadius, bottomRadius, height, radialSegments);
  },

  createPipePath(points: THREE.Vector3[], radius: number, segments: number = 8): THREE.BufferGeometry {
    const curve = new THREE.CatmullRomCurve3(points);
    return new THREE.TubeGeometry(curve, points.length * 8, radius, segments, false);
  },

  distributeOnSphere(count: number, radius: number): THREE.Vector3[] {
    const positions: THREE.Vector3[] = [];
    const phi = Math.PI * (3 - Math.sqrt(5)); // Golden angle

    for (let i = 0; i < count; i++) {
      const y = 1 - (i / (count - 1)) * 2;
      const radiusAtY = Math.sqrt(1 - y * y);
      const theta = phi * i;
      const x = Math.cos(theta) * radiusAtY;
      const z = Math.sin(theta) * radiusAtY;
      positions.push(new THREE.Vector3(x, y, z).multiplyScalar(radius));
    }
    return positions;
  },

  distributeOnCircle(count: number, radius: number, y: number = 0): THREE.Vector3[] {
    const positions: THREE.Vector3[] = [];
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2;
      positions.push(new THREE.Vector3(Math.cos(angle) * radius, y, Math.sin(angle) * radius));
    }
    return positions;
  }
};