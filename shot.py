import asyncio,time
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await (await b.new_context(viewport=dict(width=390,height=844),timezone_id='America/Denver')).new_page()
    pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda c:print('con',c.type,c.text[:200]) if c.type in('error','warning') else None)
    t=time.time(); await pg.goto('http://localhost:8000/fishing/3d.html?w=elevenmile-canyon')
    await pg.wait_for_selector('#panel:not([hidden])',timeout=120000); print('ready',time.time()-t)
    async def idle():
      try: await pg.wait_for_function("__3d.map.areTilesLoaded()&&!__3d.map.isMoving()",timeout=60000)
      except Exception as e: print('idle timeout')
      await pg.wait_for_timeout(6000)
    async def shot(n): await idle(); await pg.screenshot(path=f'shots/{n}.jpg',type='jpeg',quality=82); print(n,await pg.evaluate("[__3d.map.getCenter().toArray(),__3d.map.getZoom(),__3d.map.getPitch(),document.querySelector('#where').textContent,document.querySelector('#sunhere').textContent,document.querySelector('#pct').textContent,document.querySelector('#timev').textContent]"))
    setv="(a)=>{const e=document.querySelector(a[0]);e.value=a[1];e.dispatchEvent(new Event(a[2]||'input'))}"
    await shot('1start')
    await pg.evaluate(setv,['#pos',45]); await shot('2tunnel')
    await pg.evaluate(setv,['#time',930]); await shot('3tunnel1530')
    await pg.evaluate(setv,['#pos',100]); await pg.evaluate(setv,['#time',720]); await shot('4mid')
    await pg.click('#base'); await shot('5topo'); await pg.click('#base')
    await pg.evaluate(setv,['#date','2027-06-21','change']); await pg.evaluate(setv,['#time',480]); await shot('6june8am')
    a=await pg.evaluate("document.querySelector('#posv').textContent"); await pg.click('#fly'); await pg.wait_for_timeout(9000); await pg.screenshot(path='shots/7flying.jpg',type='jpeg',quality=82)
    print('fly',a,await pg.evaluate("document.querySelector('#posv').textContent")); await pg.click('#fly')
    print(await pg.evaluate("[0,20,45,75,100,130,160].map(i=>__3d.sunTimes(i))"))
    await pg.set_viewport_size(dict(width=1280,height=800)); await pg.evaluate(setv,['#pos',20]); await shot('8desk')
    await pg.set_viewport_size(dict(width=390,height=844)); await pg.goto('http://localhost:8000/fishing/index.html'); await pg.click('#wGo'); await pg.wait_for_timeout(8000)
    await pg.evaluate("location.hash='w=elevenmile-canyon'"); await pg.wait_for_timeout(4000); await pg.reload(); await pg.click('#wGo'); await pg.wait_for_timeout(6000)
    e=await pg.query_selector('.btn3d'); await e.scroll_into_view_if_needed(); await pg.wait_for_timeout(800); await pg.screenshot(path='shots/9button.jpg',type='jpeg',quality=82)
    await e.click(); await pg.wait_for_selector('#panel:not([hidden])',timeout=90000); await pg.click('#back'); await pg.wait_for_timeout(5000)
    print('back',pg.url,'welcome hidden',await pg.evaluate("document.getElementById('welcome').hidden"))
    await b.close()
asyncio.run(m())
