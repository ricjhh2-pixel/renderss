const LINES = [
  'Kalau kamu menemukan *sumur* *kering* di belakang rumah, itu cuma terlihat seperti lubang tua.',
  'Tapi beberapa meter di bawah tanah, suhunya selalu *stabil* dan *sejuk* sepanjang tahun.',
  'Jadi kamu turun lewat tangga, lalu menggali ke samping untuk membuat *ruang* *pertama.*',
  'Tapi tekanan tanah di sekelilingnya bisa membuat dinding galian *runtuh* kapan saja.',
  'Jadi kamu memasang dinding *beton* *bertulang* untuk menahan tekanan tanah itu.',
  'Tapi saat hujan deras, air bisa mengalir masuk lewat bibir sumur dan *membanjiri* lantai.',
  'Jadi kamu menutup bagian atasnya dengan *palka* *baja* kedap air dan saluran pembuangan.',
  'Tapi di ruang tertutup, udara cepat *pengap* dan oksigen bisa berkurang.',
  'Jadi kamu memasang *pipa* *ventilasi* dengan kipas yang menarik udara segar ke bawah.',
  'Tapi jauh di dalam tanah, seluruh ruangan masih *gelap* *gulita.*',
  'Jadi kamu memasang *panel* *surya* dan baterai di halaman untuk menyalakan lampu hangat.',
  'Lalu kamu menggali *lantai* *kedua* di bawahnya untuk bar kopi, sofa, dan tangki air bersih.',
  'Selamat, kamu baru saja membangun *bungker* *kafe* *dua* *lantai* di bawah sumur tua.',
];
const SECONDS = 63.3, U = -2.6, B = -5.2, RH = 2.5, UW = 2.9, CW = 2.7;
place('garden', {top: false});
const home = burrow({
  rooms: {
    shaft: [-.7, B, 1.4, -B],
    upper: [.7, U, UW, RH],
    cafe: [-.7 - CW, B, CW, RH],
    tank: [.7, B, UW, RH],
  },
});
const F = home.front, stone = () => M.brick(1.5, '#8f5f4a');

const well = group();
box(1.4, -B, .75, stone(), 0, B / 2 - .02, -F + .375, well, .01);
box(1.42, .16, .76, M.grass(2), 0, .03, -F + .37, well, .02);
const plugUpper = box(.16, RH, 2.24, stone(), .72, U + RH / 2, .38, well, .01);
const plugCafe = box(.16, RH, 2.24, stone(), -.72, B + RH / 2, .38, well, .01);
const plugTank = box(.16, RH, 2.24, stone(), .72, B + RH / 2, .38, well, .01);
box(.16, .14, 2.24, stone(), .72, -2.65, .38, well, .01);
box(.16, 2.6, 2.24, stone(), -.72, -1.3, .38, well, .01);
turned([[.95, 0], [.95, .72]], stone(), 0, .08, .35, well, {wall: .24, cut: Math.PI, cutMat: stone()});
for (let i = 0; i < 9; i++) {
  const a = Math.PI * (1 + i / 8);
  const b = box(.36, .12, .3, M.rock(1, '#a9a196'), Math.cos(a) * .83, .84, .35 + Math.sin(a) * .83, well, .03);
  b.rotation.y = -a + Math.PI / 2;
}
[-1, 1].forEach((s) => box(.11, 2.05, .11, M.planks(1.2), s * .85, 1.15, .3, well));
[-1, 1].forEach((s) => {
  const r = box(2.3, .05, .8, M.planks(1), 0, 2.28, .3 + s * .33, well, .01);
  r.rotation.x = s * .58;
});
cyl(.065, 1.7, M.wood(1), 0, 1.72, .3, well, 'x');
for (let i = 0; i < 5; i++) ring(.082, .02, M.matte('#c9a672'), -.12 + i * .05, 1.72, .3, well).rotation.y = Math.PI / 2;

const LZ = -.62;
ladder(-B + .9, 0, B, LZ, well, M.steel('#d9a520'));
model('shrub_02', -5.2, .1, -3.6);
model('shrub_02', 5.2, .1, -4.0, scene, {turn: 90});
model('tree_stump_01', -2.7, .06, -1.65, scene, {size: .72});
model('watering_can_metal_01', 2.0, .1, -.55, scene, {turn: 40, size: 1.2});
model('planter_box_02', 3.0, .1, -2.5);
for (let i = 0; i < 11; i++) {
  box(.12, 1.2, .05, M.planks(1, '#a98f72'), -5.5 + i * 1.1, .65, -5.4);
  box(1.1, .1, .04, M.planks(1, '#a98f72'), -4.95 + i * 1.1, .45, -5.45);
  box(1.1, .1, .04, M.planks(1, '#a98f72'), -4.95 + i * 1.1, .95, -5.45);
}

const hookDust = steam(16, '#b09172');
const thermo = group(1.55, -1.55, F + .06);
box(.58, 1.65, .06, M.wood(1), 0, 0, 0, thermo);
box(.46, 1.5, .03, M.ceramic(), 0, 0, .035, thermo);
cyl(.042, 1.08, M.glass(), 0, .12, .088, thermo);
ball(.095, M.paint('#d3261b'), 0, -.46, .088, thermo);
const redMerc = cyl(.028, 1, M.paint('#d3261b'), 0, 0, .088, thermo);
for (let i = 0; i < 9; i++) box(i % 4 ? .08 : .14, .014, .01, M.plastic(), .12, -.34 + i * .11, .056, thermo, .002);

home.upper.line({wall: M.concrete(2.5, '#d2ccc0'), floor: M.parquet(2), left: false});
home.cafe.line({wall: M.plaster(2.5, '#e0d6c5'), floor: M.parquet(2, '#8b5e3c'), right: false});
home.tank.line({wall: M.concrete(2.5, '#aeb3b3'), floor: M.floor(2.5), left: false});

const clods = Array.from({length: 34}, (_, i) => {
  const m = lump(.08 + (i * 7 % 5) * .038, M.soil(1, '#a87a55'), 0, 0, 0, scene, i);
  m.scale.set(1, .7 + (i % 3) * .15, .9);
  return m;
});
const lid = hatch(1.5, 0, .92, .35, scene);
const rain = Array.from({length: 130}, () => {
  const m = put(new THREE.CylinderGeometry(.008, .008, .5, 6), M.water('#cfe6f2', .6));
  m.castShadow = false;
  return m;
});
const pours = [0, 1, 2, 3].map((k) =>
  flow([
    [-.6 + k * .1, .8, .3 + k * .08],
    [-.52 + k * .08, .12, .5],
    [-.45 + k * .09, -.9, .55],
    [.2 + k * .08, -1.65, .58],
    [1.1 + k * .12, U + .12, .6],
  ], 56, .058 + k % 2 * .014, M.water('#a9d3e2', .55), scene, 1)
);
const drainPipe = pipe([[-.75, .25, F], [-1.35, .14, F + .02], [-2.2, .08, F + .02]], .045, M.alu('#9aa2a8'));

const VX = 3.15, vent = group();
cyl(.12, 2.05, M.alu('#c3c8cb'), VX, -.2, F - .02, vent);
for (const y of [.45, -.25, -.85]) ring(.13, .02, M.steel(), VX, y, F - .02, vent).rotation.x = Math.PI / 2;
turned([[.28, 0], [.28, .06], [.05, .24], [0, .24]], M.paint('#c8402f'), VX, .86, F - .02, vent);
const fan = group(VX, U + 2.05, F - .02, vent);
cyl(.26, .1, M.iron(), 0, .02, 0, fan);
for (let i = 0; i < 4; i++) {
  const b = box(.22, .012, .09, M.steel(), Math.cos(i * 1.571) * .14, -.06, Math.sin(i * 1.571) * .14, fan);
  b.rotation.set(.35, -i * 1.571, 0);
}
const airFlow = flow([[VX, 1.35, F], [VX, .05, F + .14], [VX, U + 2.1, F + .14], [VX - .55, U + 1.25, .85], [1.45, U + 1.0, .6]], 44, .042, new THREE.MeshBasicMaterial({color: '#9fe4ff'}), scene, 1.5);
const foul = steam(36, '#8f9a4a');

const sunny = [0, 1].map((i) => solar(-3.0 + i * 1.45, .08, .32, scene, 1.32, 1.0));
const cable = pipe([[-1.55, .32, F - .22], [-1.08, .12, F + .03], [-1.08, -.25, F + .03], [1.0, -.25, F + .03], [1.0, U + 2.25, F + .03], [1.0, U + .9, .88]], .032, M.rubber('#e0861a'));
const pulse = flow([[-1.55, .32, F], [-1.08, .12, F + .08], [-1.08, -.25, F + .08], [1.0, -.25, F + .08], [1.0, U + 2.25, F + .08], [1.0, U + .9, .95]], 16, .052, M.light('#ffe066', 3.2), scene, .08);
const batt = group(1.02, U + .08, .72);
box(.44, .76, .32, M.paint('#f0f1ef'), 0, .4, 0, batt);
box(.34, .1, .02, M.light('#46e07a', 1.8), 0, .6, .165, batt);
box(.46, .05, .34, M.plastic(), 0, .025, 0, batt);

const put3 = (n, x, y, z, o) => model(n, x, y + .08, z, scene, o);
const UX = home.upper.x, CX = home.cafe.x, TX = home.tank.x;
const furn = {
  upper: [
    put3('sofa_02', UX + .22, U, -.78),
    put3('modern_coffee_table_01', UX + .22, U, .3),
    put3('potted_plant_01', UX - 1.05, U, -.82),
    put3('hanging_picture_frame_02', UX + .22, U + 1.45, -1.38),
    put3('wall_clock', UX - .95, U + 1.55, -1.38),
    model('modern_ceiling_lamp_01', UX + .15, U + 2.42, .18, scene, {hang: true, size: .68}),
  ],
  cafe: [
    put3('painted_wooden_cabinet', CX - .48, B, -1.0),
    put3('vintage_electric_kettle', CX - .18, B + 1.2, -.95),
    put3('brass_pot_01', CX - .76, B + 1.2, -.95),
    put3('round_wooden_table_02', CX + .58, B, .35),
    put3('painted_wooden_chair_01', CX + .06, B, .35, {turn: 90}),
    put3('painted_wooden_chair_01', CX + 1.08, B, .35, {turn: -90}),
    put3('hanging_picture_frame_01', CX + .55, B + 1.48, -1.38),
    model('hanging_industrial_lamp', CX, B + 2.42, .12, scene, {hang: true, size: .82}),
  ],
  tank: [
    tank(.6, 1.7, TX + .58, B + .08, -.45, scene),
    put3('steel_frame_shelves_01', TX - .72, B, -1.02),
    put3('portable_generator', TX - .72, B, .45),
    put3('metal_toolbox', TX + .55, B, .72),
    put3('korean_fire_extinguisher_01', TX + 1.15, B, -.95),
    model('hanging_industrial_lamp', TX - .1, B + 2.42, .2, scene, {hang: true, size: .78}),
  ],
};
const coffeeSteam = steam(20, '#ffffff');
const hero = person('builder');

const update = (t, s, e) => {
  const at = (i, a) => lerp(s[i], e[i], a);
  const L = (i, a, b) => ease(seg(t, at(i, a), at(i, b)));
  const R = home;
  hookDust.at(t, [0, .25, .45], seg(t, .4, 1.1) * (1 - seg(t, 2.2, 3.2)), {up: .55, spread: .35, size: .38, speed: .45});
  R.shaft.dig(1);
  R.upper.dig(L(2, .14, .88));
  const dCafe0 = at(11, .04), dCafe1 = at(11, .42), dTank0 = at(11, .34), dTank1 = at(11, .76);
  R.cafe.dig(ease(seg(t, dCafe0, dCafe1)));
  R.tank.dig(ease(seg(t, dTank0, dTank1)));
  plugUpper.visible = t < at(2, .12);
  plugCafe.visible = t < dCafe0;
  plugTank.visible = t < dTank0;
  R.upper.build(L(4, .08, .75));
  R.cafe.build(seg(t, dCafe1 - .18, dCafe1 + .35));
  R.tank.build(seg(t, dTank1 - .18, dTank1 + .35));
  R.tick(t);
  arrive(thermo, t, at(1, .2), [1.8, 0, 1.4], .55);
  thermo.visible = t > at(1, .2) && t < s[2] + .15;
  thermo.scale.setScalar(1 - seg(t, s[2] - .35, s[2] + .15) * .999);
  redMerc.scale.y = .56; redMerc.position.y = -.15 + wob(t, .35) * .005;
  const cv0 = at(3, .22), fall = t > cv0 && t < s[4] + 1.3;
  clods.forEach((m, i) => {
    const a = cv0 + (i % 12) * .09, q = Math.max(0, t - a), y0 = U + 2.38, yf = U + .12 + (i % 3) * .1, y = Math.max(yf, y0 - 4.9 * q * q);
    m.visible = fall && t > a && t < s[4] + .72;
    let px = 1.0 + (i * 37 % 100) / 100 * 2.3, pz = -.95 + (i * 53 % 100) / 100 * 2.0;
    const near = Math.hypot(px - 2.0, pz - .52);
    if (near < .82) { px = 2.0 + (px - 2.0 || .01) / (near || 1) * .82; pz = Math.min(1.22, .52 + (pz - .52) / (near || 1) * .82); }
    m.position.set(px, y, pz); m.rotation.set(q * 3.1 * (y > yf), i, 0); m.scale.setScalar(Math.max(.01, 1 - ease(seg(t, s[4], s[4] + .68))));
  });
  if (t > cv0 && t < cv0 + 1.8) { home.dusty.push([2.25, U + 1.0, .5, 4.5]); home.tick(t); }
  shake = t > cv0 && t < cv0 + 1.35 ? .72 * (1 - seg(t, cv0, cv0 + 1.35)) : 0;
  const storm = seg(t, s[5] - .1, s[5] + .35) * (1 - seg(t, e[6] - .1, s[7] + .45)), shut = at(6, .52), wet = seg(t, at(5, .24), at(5, .9)) * (1 - ease(seg(t, shut + .2, s[7] + .8)));
  rain.forEach((m, i) => { m.visible = storm > i / 130; const q = (t * 1.9 + (i * 61 % 97) / 97) % 1; m.position.set(-4.8 + (i * 71 % 101) / 10.3, 6.0 - q * 5.6, -2.4 + (i * 37 % 41) / 10); });
  pours.forEach((p, k) => p.at(t + k * .37, storm * seg(t, at(5, .08), at(5, .28)) * (1 - seg(t, shut - .1, shut + .1)), 1.15));
  R.upper.water(wet * .62, t); R.shaft.water(0, t);
  arrive(lid, t, at(6, .04), [0, 3, 0], .5); lid.open(1 - out(seg(t, shut - .35, shut)));
  arrive(drainPipe, t, at(6, .22), [-1.2, 0, 0], .45);
  const bad = seg(t, at(7, .2), at(7, .8)) * (1 - seg(t, at(8, .48), e[8] + .3));
  foul.at(t, [UX - .3, U + .65, .45], bad * .85, {up: 1.05, spread: 2.6, size: 1.25, speed: .24});
  arrive(vent, t, at(8, .06), [0, 5.5, 0], .65); fan.rotation.y = t * 16 * seg(t, at(8, .28), at(8, .58));
  airFlow.at(t, seg(t, at(8, .35), at(8, .68)) * (1 - seg(t, s[9] - .3, s[9])), .58);
  const on = seg(t, at(10, .74), at(10, .86)), night = ease(seg(t, s[9] - .1, at(9, .48))) * (1 - .75 * ease(seg(t, at(10, .02), at(10, .18)))) * (1 - on);
  dark(night);
  sunny.forEach((o, i) => arrive(o, t, at(10, .05) + i * .15, [0, 3, 0], .5));
  arrive(cable, t, at(10, .28), [0, 0, .6], .4); arrive(batt, t, at(10, .36), [0, 1.5, 1], .45);
  pulse.at(t, seg(t, at(10, .4), at(10, .54)) * (1 - seg(t, s[11] - .2, s[11])), .55);
  R.upper.lamp(on * .95 + .22 * seg(t, s[2], e[2]) * (1 - seg(t, s[9], at(9, .4))));
  R.cafe.lamp(.95 * seg(t, dCafe1 - .05, dCafe1 + .45), '#ffcb80');
  R.tank.lamp(.75 * seg(t, dTank1 - .05, dTank1 + .45), '#cde8ff');
  furn.upper.forEach((o, i) => pop(o, t, at(10, .78) + i * .1));
  furn.cafe.forEach((o, i) => pop(o, t, dCafe1 + .08 + i * .08));
  furn.tank.forEach((o, i) => pop(o, t, dTank1 + .08 + i * .08));
  furn.tank[0].level(.12 + .78 * ease(seg(t, dTank1 + .35, dTank1 + 1.8)));
  coffeeSteam.at(t, [CX - .18, B + 1.55, -.95], seg(t, dCafe1 + .5, dCafe1 + 1.2) * .72, {up: .65, spread: .18, size: .28, speed: .45});
  const Z = LZ + .4, fl = Math.max(0, .08 - .1 * (1 - ease(L(4, .08, .75))));
  hero.act(t, [
    {at: 0, x: 2.35, y: .1, z: .7, do: 'idle', face: -55}, {at: .15, x: 1.35, do: 'point', to: [0, .35, .42], face: -90},
    {at: s[1] - .4, x: 0, y: -.6, z: Z, dur: .02, do: 'hold', face: 180}, {at: s[1] - .35, y: U, dur: Math.max(.8, at(1, .82) - s[1] + .35), do: 'look', face: 55},
    {at: s[2], x: .08, y: U, z: .42, do: 'dig', face: 90}, {at: at(2, .88), x: 2.0, y: U + fl, z: .52, do: 'look', face: 15},
    {at: cv0 + .08, y: U + fl, do: 'crouch', face: 0}, {at: s[4] + .72, y: U + fl, do: 'work', face: 145}, {at: at(4, .78), y: U + fl, do: 'look', face: 10},
    {at: at(5, .18), x: 0, y: U, z: Z, do: 'idle', face: 180, dur: .95}, {at: at(5, .18) + 1.15, y: U + 1.1, dur: Math.max(.8, shut - at(5, .18) - 1.2), do: 'hold', face: 180},
    {at: s[7] - .15, y: U, dur: 1.2}, {at: s[7] + 1.15, x: 1.75, y: U + .08, z: .58, do: 'crouch', face: 0},
    {at: at(8, .55), do: 'look', face: 65}, {at: at(9, .28), do: 'look', face: -20}, {at: at(10, .78), x: 1.72, z: .72, do: 'cheer', face: 0},
    {at: s[11] - .1, x: 0, y: U, z: Z, dur: .75, do: 'hold', face: 180}, {at: at(11, .28), y: B, dur: 1.25, do: 'hold', face: 180},
    {at: at(11, .6), x: CX + .55, y: B + .08, z: .82, do: 'point', to: [CX - .45, B + 1.1, -.9], face: -65}, {at: s[12] - .2, x: CX + .1, y: B + .08, z: .42, do: 'wave', face: 0, dur: .7},
  ]);
  cam(t, [
    {at: 0, x: .65, y: 1.0, dist: 12.2, yaw: -14, pitch: 10}, {at: .7, x: .25, y: .72, dist: 13.0, yaw: 6, pitch: 14, dur: 2.5},
    {at: at(0, .72), x: .35, y: -1.35, dist: 11.2, yaw: 8, pitch: 6, dur: 1.6}, {at: at(1, .45), x: .65, y: -1.65, dist: 11.5, yaw: -6, pitch: 5, dur: 1.5},
    {at: s[2] - .1, x: 1.55, y: U + 1.2, dist: 12.8, yaw: 12, pitch: 6, dur: 1.3}, {at: s[3] - .1, x: 2.15, y: U + 1.18, dist: 11.2, yaw: -8, pitch: 5, dur: .9},
    {at: s[4], x: 1.95, y: U + 1.25, dist: 13.5, yaw: 8, pitch: 6, dur: 1.4}, {at: s[5] - .25, x: .75, y: -.9, dist: 19.5, yaw: -8, pitch: 8, dur: 1.0},
    {at: at(5, .58), x: 1.5, y: U + 1.32, dist: 13.8, yaw: 6, pitch: 5, dur: 1.2}, {at: s[6] - .15, x: -.1, y: .55, dist: 11.2, yaw: 12, pitch: 16, dur: 1.1},
    {at: s[7], x: 1.85, y: U + 1.25, dist: 12.2, yaw: -8, pitch: 5, dur: 1.2}, {at: s[8], x: 2.2, y: -.65, dist: 17.5, yaw: 10, pitch: 7, dur: 1.0},
    {at: at(8, .6), x: 2.35, y: U + 1.4, dist: 12.8, yaw: -6, pitch: 5, dur: 1.1}, {at: s[9], x: 1.95, y: U + 1.2, dist: 11.4, yaw: 6, pitch: 4, dur: 1.2},
    {at: s[10] - .2, x: -1.6, y: .35, dist: 16.5, yaw: 14, pitch: 14, dur: 1.0}, {at: at(10, .42), x: .75, y: -1.3, dist: 20.5, yaw: 4, pitch: 6, dur: 1.0},
    {at: at(10, .72), x: 2.1, y: U + 1.25, dist: 13.5, yaw: -6, pitch: 5, dur: 1.0}, {at: s[11] - .1, x: -.25, y: B + 1.65, dist: 24.5, yaw: 10, pitch: 6, dur: 1.3},
    {at: dTank0 + .5, x: .1, y: B + 1.35, dist: 26.5, yaw: -6, pitch: 5, dur: 1.4}, {at: s[12] - .25, x: .1, y: -2.25, dist: 28.0, yaw: 0, pitch: 6, dur: 1.9},
  ]);
};
const SOUNDS = (s, e) => { const a = (i, k) => lerp(s[i], e[i], k); return [[a(2, .22), 'thud', .32], [a(2, .48), 'thud', .32], [a(3, .22), 'thud', .85], [a(3, .42), 'thud', .62], [a(4, .7), 'click', .42], [a(6, .52), 'thud', .82], [a(8, .28), 'click', .42], [a(10, .78), 'ding', .48], [a(11, .3), 'thud', .35], [a(11, .68), 'thud', .35], [a(12, .2), 'ding', .36]]; };
