const {chromium}=require(process.argv[2]);
const E=__dirname;
(async()=>{
  let b; try{b=await chromium.launch()}catch(e){b=await chromium.launch({channel:'chrome'})}
  const page=await b.newPage({viewport:{width:1200,height:700}});
  await page.goto('http://127.0.0.1:4796/');
  await page.locator('input[type=email]').last().fill('director@example.com');
  await page.locator('input[type=password]').fill('directorpass123');
  await page.locator('input[type=password]').press('Enter');
  const card=page.locator('section.card').filter({has:page.locator('h2',{hasText:'Neuhrazené faktury'})});
  await card.waitFor(); await page.waitForTimeout(3000);
  console.log('card "Neuhrazené faktury":\n'+(await card.innerText()).slice(0,600));
  console.log('table rows: '+await card.locator('tbody tr').count());
  const r=await page.evaluate(async()=>{const l=await (await fetch('/api/billing/invoices')).json();const o=await (await fetch('/api/billing/overview')).json();return {returned:l.length,first:l[0].number,last:l[l.length-1].number,unpaidInReturned:l.filter(i=>!i.paid_on).length,unpaid_count:o.unpaid_count,unpaid_total:o.unpaid_total}});
  console.log('API: '+JSON.stringify(r));
  await page.screenshot({path:E+'/WEB-2.png'});
  await b.close();
})();
