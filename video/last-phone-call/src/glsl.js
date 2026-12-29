// Shared GLSL: hashes, value noise, fbm and the "global" uniform block used by every material.
import * as T from 'three';
export const NOISE = /* glsl */`
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec3 p){return vn(p)*.5+vn(p*2.03)*.25+vn(p*4.1)*.125+vn(p*8.2)*.0625;}
float fbm2(vec2 p){return vn2(p)*.5+vn2(p*2.03+7.)*.25+vn2(p*4.1+3.)*.125+vn2(p*8.2)*.0625;}
`;
const v3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
// one shared object: every patched material points at these uniforms
export const G = {
  uT: { value: 0 }, uSeed: { value: 0 },
  // analytic area emitters that light everything without a lightmap (cast, door, curtains)
  uEP: { value: [v3(), v3(), v3(), v3()] }, uEC: { value: [v3(), v3(), v3(), v3()] }, uEW: { value: [.3, .3, .3, .3] }, uAmb: { value: v3() },
  uLA: { value: v3() }, uLB: { value: v3() }, uLC: { value: v3() },          // lightmap group gains
  uBulge: { value: [new T.Vector4(), new T.Vector4(), new T.Vector4()] }, uBreath: { value: 0 },   // supernatural displacement
  uCrack: { value: new T.Vector4(0, 0, 0, 0) }, uDis: { value: 0 }, uDisC: { value: v3() }, uWind: { value: .3 }, uWet: { value: 0 },
};
export const AMBIENT = /* glsl */`
uniform vec3 uEP[4],uEC[4],uAmb;uniform float uEW[4];
vec3 areaAmbient(vec3 p,vec3 n){vec3 e=uAmb*(.65+.35*n.y);
 for(int i=0;i<4;i++){vec3 d=uEP[i]-p;float q=dot(d,d);d/=sqrt(q);float w=uEW[i];float c=max(0.,(dot(n,d)+w)/(1.+w));e+=uEC[i]*c*c/(.6+q);}return e;}
`;
export const FSQ = /* glsl */`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
