import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DATA, compareRows, filterRows } from './contact-tables.js';

const fixture = [
  {handle:'ten',price_usd:10,followers:100,has_price:true,axiom:true,formal:true,label:'ok',contact:'sent',source:'Doomers',notes:{zh:'数学',en:'Mathematics'}},
  {handle:'two',price_usd:2,followers:20,has_price:true,axiom:null,formal:false,label:'',contact:'quoted',source:'GrowthMatrix',notes:{zh:'AI 教育',en:'AI education'}},
  {handle:'unknown',price_usd:null,followers:null,has_price:true,axiom:null,formal:false,label:'',contact:'quoted',source:'Doomers',notes:{zh:'币种未注明',en:'Currency unstated'}},
  {handle:'zero',price_usd:0,followers:0,has_price:true,axiom:null,formal:false,label:'ok',contact:'replied',source:'Doomers',notes:{zh:'测试零值',en:'Zero value'}},
];
test('numeric sorting preserves zero and puts missing values last in either direction', () => {
  assert.deepEqual([...fixture].sort((a,b)=>compareRows(a,b,'price_usd','asc')).map(r=>r.handle),['zero','two','ten','unknown']);
  assert.deepEqual([...fixture].sort((a,b)=>compareRows(a,b,'price_usd','desc')).map(r=>r.handle),['ten','two','zero','unknown']);
  for(const direction of ['asc','desc'])assert.equal([...fixture].sort((a,b)=>compareRows(a,b,'formal',direction))[0].handle,'ten');
});
test('price limits exclude prices with unknown currencies, and zero is a real limit', () => {
  assert.deepEqual(filterRows(fixture,{maxPrice:2}).map(r=>r.handle),['two','zero']);
  assert.deepEqual(filterRows(fixture,{maxPrice:0}).map(r=>r.handle),['zero']);
  assert.equal(filterRows(fixture,{maxPrice:''}).length,4);
});
test('search and filters combine without treating unknown Axiom/labels as confirmed', () => {
  assert.deepEqual(filterRows(fixture,{query:'数学',source:'Doomers',axiom:'yes',label:'ok',formal:true}).map(r=>r.handle),['ten']);
  assert.equal(filterRows(fixture,{query:'AI EDUCATION'})[0].handle,'two');
  assert.equal(filterRows(fixture,{axiom:'unknown'}).length,3);
  assert.equal(filterRows(fixture,{contact:'sent'})[0].handle,'ten');
});
test('one account has one row and one group; single cases never masquerade as repeated medians', () => {
  assert.equal(new Set(DATA.rows.map(r=>r.handle.toLowerCase())).size,DATA.rows.length);
  assert.ok(DATA.rows.some(r=>r.group==='cooperation'));
  assert.ok(DATA.rows.some(r=>r.group==='scholars'&&r.formal));
  for(const r of DATA.rows){
    assert.ok(['cooperation','scholars'].includes(r.group));
    if(r.quote_views!==null)assert.ok(r.quote_n>=2);
    if(r.has_price)assert.ok(Number.isFinite(r.followers),r.handle);
    for(const k of ['followers','price_usd','ordinary_views','quote_views','case_views'])if(r[k]!==null)assert.ok(Number.isFinite(r[k])&&r[k]>=0,`${r.handle}: ${k}`);
    assert.ok(!/\b[^\s@]+@[^\s@]+\.[a-z]{2,}\b/i.test(JSON.stringify(r.notes)),r.handle);
  }
});

test('browser controls: sorting, combined filters, independent tables, unknowns, reset and mobile', {skip:!process.env.CONTACT_TABLES_BROWSER}, async () => {
  const {createServer}=await import('node:http');
  const {readFile}=await import('node:fs/promises');
  const {chromium}=await import('playwright-chromium');
  const script=await readFile(new URL('./contact-tables.js',import.meta.url),'utf8');
  const embeds={};
  for(const lang of ['zh','en']){
    const chapter=await readFile(new URL(`../${lang}/ch07-x-quotes.md`,import.meta.url),'utf8');
    embeds[lang]=chapter.match(/<div data-contact-tables[\s\S]*?<\/script>/)[0];
  }
  const server=createServer((req,res)=>{
    if(req.url==='/x-contact-tables.js'){res.setHeader('Content-Type','text/javascript');res.end(script);return;}
    const lang=req.url.includes('en')?'en':'zh';
    res.setHeader('Content-Type','text/html; charset=utf-8');
    res.end(`<!doctype html><html lang="${lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{--bg:#111827;background:var(--bg);color:#e5e7eb;margin:24px;font:16px system-ui}main{max-width:1000px;margin:auto}a{color:#c4b5fd}</style><main>${embeds[lang]}</main></html>`);
  });
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch({headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/zh`);
    await page.waitForSelector('[data-group=cooperation] tbody tr[data-handle]');
    const coop=page.locator('[data-group=cooperation]'),sch=page.locator('[data-group=scholars]');
    assert.equal(await page.locator('.xc-section').count(),2);
    assert.equal(await coop.locator('tbody tr[data-handle]').count(),DATA.rows.filter(r=>r.group==='cooperation'&&r.has_price).length);
    const scholarCount=await sch.locator('tbody tr[data-handle]').count();
    await coop.locator('th[data-key=price_usd] button').click();
    const descending=await coop.locator('tbody tr[data-handle]').evaluateAll(rows=>rows.map(r=>r.dataset.handle));
    const lookup=new Map(DATA.rows.map(r=>[r.handle,r]));
    const prices=descending.map(h=>lookup.get(h).price_usd),known=prices.filter(v=>v!==null);
    assert.deepEqual(known,[...known].sort((a,b)=>b-a));
    assert.ok(prices.slice(known.length).every(v=>v===null));
    await coop.getByRole('searchbox').fill('Ronycoder');
    assert.equal(await coop.locator('tbody tr[data-handle]').count(),1);
    assert.equal(await sch.locator('tbody tr[data-handle]').count(),scholarCount);
    await coop.getByRole('button',{name:'重置',exact:true}).click();
    await coop.getByLabel('全部 Axiom 记录',{exact:true}).selectOption('yes');
    await coop.getByLabel('全部标签状态',{exact:true}).selectOption('ok');
    const filtered=await coop.locator('tbody tr[data-handle]').evaluateAll(rows=>rows.map(r=>r.dataset.handle));
    assert.ok(filtered.length>0&&filtered.every(h=>lookup.get(h).axiom===true&&lookup.get(h).label==='ok'));
    await coop.getByRole('searchbox').fill('not-an-account-xyz');
    assert.equal(await coop.locator('tbody tr[data-handle]').count(),0);
    await coop.getByRole('button',{name:'重置',exact:true}).click();
    await page.screenshot({path:'/tmp/contact-tables-desktop.png'});
    await sch.getByLabel('只看形式化专业',{exact:true}).check();
    assert.ok(await sch.locator('tbody tr[data-handle]').count()>0);
    await sch.screenshot({path:'/tmp/contact-tables-scholars.png'});
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.evaluate(()=>scrollTo(0,0));
    await page.screenshot({path:'/tmp/contact-tables-mobile.png'});
    await page.goto(`http://127.0.0.1:${server.address().port}/en`);
    await page.waitForSelector('[data-group=cooperation] tbody tr[data-handle]');
    assert.equal(await page.getByRole('heading',{name:'2 · Scholars and experts'}).count(),1);
    assert.deepEqual(errors,[]);
  } finally {await browser.close();await new Promise(r=>server.close(r));}
});
