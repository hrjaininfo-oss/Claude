"use client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef } from "react";
import { BoxGeometry, ExtrudeGeometry, type Group, PMREMGenerator } from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";
import { A_PATH } from "./marks";

/** Studio reflections generated on the GPU, so there is no HDR to download. */
function Studio() {
  const get = useThree((s) => s.get);
  useEffect(() => {
    const { gl, scene } = get();
    const pmrem = new PMREMGenerator(gl);
    const room = new RoomEnvironment();
    const target = pmrem.fromScene(room, 0.03);
    scene.environment = target.texture;
    return () => {
      scene.environment = null;
      target.dispose();
      room.dispose();
      pmrem.dispose();
    };
  }, [get]);
  return null;
}

function Mark() {
  const group = useRef<Group>(null);
  const { letter, bar } = useMemo(() => {
    const { paths } = new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${A_PATH}"/></svg>`);
    const letter = new ExtrudeGeometry(paths.flatMap((p) => SVGLoader.createShapes(p)), { depth: 11, bevelEnabled: true, bevelThickness: 1, bevelSize: 0.7, bevelSegments: 3 });
    letter.translate(-47, -50, -5.5);
    return { letter, bar: new BoxGeometry(108, 2.4, 3) };
  }, []);

  useFrame((state, delta) => {
    const g = group.current!;
    g.rotation.y += Math.min(delta, 0.05) * 0.42;
    g.rotation.x += (state.pointer.y * 0.16 - g.rotation.x) * 0.04;
    g.position.y = Math.sin(state.clock.elapsedTime * 0.6) * 0.05;
  });

  return (
    <group ref={group} scale={0.026}>
      <mesh geometry={letter} rotation-x={Math.PI}>
        <meshStandardMaterial color="#c5a880" metalness={1} roughness={0.24} envMapIntensity={1.25} />
      </mesh>
      <mesh geometry={bar} position-y={-19}>
        <meshStandardMaterial color="#f5f1ea" metalness={0.9} roughness={0.18} />
      </mesh>
    </group>
  );
}

export default function Monogram3D({ active }: { active: boolean }) {
  return (
    <Canvas dpr={[1, 1.75]} camera={{ position: [0, 0, 5.4], fov: 38 }} frameloop={active ? "always" : "never"} gl={{ antialias: true, alpha: true, powerPreference: "low-power" }}>
      <Studio />
      <directionalLight position={[3, 4, 5]} intensity={1.6} color="#ffe7c4" />
      <Mark />
    </Canvas>
  );
}
