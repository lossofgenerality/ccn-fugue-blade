// Photograph Hoshino in named poses on a white ground, as PNG with alpha.
const { chromium } = require('playwright');
const fs = require('fs');
const shots = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1000, height: 1000 } });
  p.on('console', m => { if (m.type() === 'error') console.log('ERR', m.text()); });
  await p.goto('http://127.0.0.1:8124/ui/hoshino-dance_v002.html?capture=1');
  await p.waitForFunction(() => window.HOSHINO && HOSHINO.P);
  await p.evaluate(() => HOSHINO.ready);
  await p.evaluate(() => {
    const H = HOSHINO, THREE_ = null;
    H.scene.fog = null;
    H.scene.background = null;
    H.renderer.setClearColor(0x000000, 0);
    H.scene.traverse(o => { if (o.isMesh && o.geometry && (o.geometry.type === 'CircleGeometry' || o.geometry.type === 'RingGeometry')) o.visible = false; });
    document.querySelectorAll('header,#waza,#section,footer,#bar').forEach(e => e.style.display = 'none');
  });
  for (const s of shots) {
    await p.evaluate(s => { HOSHINO.size(s.w, s.h); HOSHINO.camera.fov = s.fov || 34; HOSHINO.camera.updateProjectionMatrix(); HOSHINO.still(s.pose, s.yaw || 0, s.cam, s.look || [0, 1.1, 0]); }, s);
    const url = await p.evaluate(() => HOSHINO.renderer.domElement.toDataURL('image/png'));
    fs.writeFileSync(s.out, Buffer.from(url.split(',')[1], 'base64'));
    console.log('wrote', s.out);
  }
  await b.close();
})();
