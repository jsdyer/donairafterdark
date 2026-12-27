import test from 'node:test';
import assert from 'node:assert/strict';
import {orderTotals, pickupTime} from '../web/pickup.mjs';
import {quote as clam} from '../merged/clamcounter/web/model.mjs';
import {quote as donair, starter} from '../web/model.mjs';

test('both order types round HST on the subtotal and keep an unpriced portion unknown',()=>{
  const basket = {...starter,qty:2,cups:0,tax:true};
  const shop = {prices:{entry:1495},sauces:[]};
  assert.equal(donair(shop,basket).total,clam(1495,2,true).total);
  assert.equal(clam(1495,2,true).total,3409);
  assert.equal(clam(null,2,false).total,null);
  assert.equal(donair(shop,{...basket,cups:1}).total,null);
  assert.deepEqual(orderTotals(25,true),{subtotal:25,hst:4,total:29});
});
test('time links carry one valid Halifax time without importing a private order',()=>{
  assert.deepEqual(pickupTime('#pickup=2026-12-17&time=12%3A10'),{date:'2026-12-17',time:'12:10'});
  for(const bad of ['#pickup=2027-03-14&time=02:30','#pickup=2026-12-01&time=12:10&qty=1','#pickup=2026-12-01&time=25:00','#planner'])
    assert.equal(pickupTime(bad),null);
});
