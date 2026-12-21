// X right, Y up, Z towards the typist. The switch plate and upper frame share
// a tilted coordinate system; the machined base and feet sit flat on the desk.
import {buildExterior} from './exterior.js';
import {smoothFillets} from './surface.js';
import {buildUnderside} from './underside.js';
import {seatSideWalls} from './front-corners.js';

export const PITCH_ANGLE = 5.5 * Math.PI / 180;

const underside = z => -20.4 + z * Math.tan(PITCH_ANGLE);

function rounded(T, x, y, w, h, r) {
  const s = new T.Shape();
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

function polygon(T, points) {
  const s = new T.Shape();
  points.forEach(([x,y], i) => i ? s.lineTo(x,y) : s.moveTo(x,y));
  s.closePath();
  return s;
}

export async function buildCase(T, group, keys) {
  const finish = (color, roughness, metalness) =>
    new T.MeshStandardMaterial({color, roughness, metalness});
  const shell = new T.MeshPhysicalMaterial({color:'#efd9d3',roughness:.49,metalness:.29,
    clearcoat:.15,clearcoatRoughness:.48});
  const lip = new T.MeshPhysicalMaterial({color:'#f2dfd9',roughness:.46,metalness:.29,
    clearcoat:.15,clearcoatRoughness:.45});
  const lining = finish('#e8d5d3',.65,.20);
  const guide = finish('#e3e7df',.62,.12);
  const plateFinish = finish('#d2d2ce',.43,.70);
  const pocket = finish('#68525b',.61,.22);
  const rose = finish('#d9b8b4',.38,.75);
  const groove = finish('#ac8e8c',.51,.52);
  const metal = finish('#bab9b6',.28,.88);

  const shoe = finish('#584b51',.83,.1);
  const sideOrientation = new T.Matrix4().makeBasis(
    new T.Vector3(0,0,1), new T.Vector3(0,1,0), new T.Vector3(-1,0,0));
  function solid(name, shape, depth, material, plane, xyz, bevel=.32, parent=group) {
    const geom = new T.ExtrudeGeometry(shape,{depth, curveSegments:9, bevelEnabled:bevel>0,
      bevelThickness:bevel, bevelSize:bevel, bevelSegments:3, steps:1});
    if(bevel>0)smoothFillets(geom);
    if (plane==='horizontal') geom.rotateX(-Math.PI/2);
    if (plane==='side') geom.applyMatrix4(sideOrientation);
    const m = new T.Mesh(geom,material);
    m.name=name; m.position.set(...xyz); m.castShadow=true; m.receiveShadow=true;
    parent.add(m); return m;
  }
  function box(name,w,h,d,material,x,y,z,parent=group) {
    const m = new T.Mesh(new T.BoxGeometry(w,h,d),material);
    m.name=name; m.position.set(x,y,z); m.castShadow=true; m.receiveShadow=true;
    parent.add(m); return m;
  }
  function disc(name,r,h,material,position,normal,parent=group,segments=30) {
    const m=new T.Mesh(new T.CylinderGeometry(r,r,h,segments),material);
    m.name=name; m.position.set(...position);
    m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),new T.Vector3(...normal));
    m.castShadow=true; m.receiveShadow=true; parent.add(m); return m;
  }
  buildExterior(T,group,keys,{solid,box,rounded,disc,polygon},
    {shell,lip,lining,guide,pocket,rose,groove,metal,shoe,plateFinish});

  // The lower pan is horizontal in world space. The removable panels and
  // weight are on the underside, independently of the inclined switch plane.
  const base=new T.Group();
  base.position.y=underside(0);
  base.rotation.x=-PITCH_ANGLE; group.add(base);
  buildUnderside(T,base,{solid,rounded,disc},{shell,lip,lining,rose,metal,pocket});
  seatSideWalls(T,group);
}
