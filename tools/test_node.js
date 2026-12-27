// Only run our own script with simulated Loon callbacks, without network access.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const source = fs.readFileSync(require.resolve('../scripts/node.js'), 'utf8');
function run(mode, params = {nodeInfo:{name:'A<B', address:'local.invalid', port:443}}) {
  const calls = [], results = [];
  let expire;
  vm.runInNewContext(source, {
    $environment:{params}, $argument:mode, $done:r => results.push(r.htmlMessage),
    setTimeout:fn => { expire=fn; return 1; }, clearTimeout:()=>{},
    $httpClient:{get:(req, cb) => {
      assert.equal(req.node, 'A<B');
      assert.match(req.url, /^https:\/\//);
      assert(!req.url.includes('local.invalid'));
      calls.push(cb);
    }}
  });
  return {calls, results, expire};
}
const route = run('route');
route.calls[0](null, {status:200}, 'ip=192.0.2.1\nloc=JP\n');
assert.match(route.results[0], /A&lt;B.*local\.invalid:443.*192\.0\.2\.1.*JP/);
const geo = run('geo');
geo.calls[0](null, {statusCode:200}, JSON.stringify({success:true,ip:'192.0.2.1',country:'Japan',connection:{asn:42}}));
assert.match(geo.results[0], /Japan.*AS42/);
const invalid = run('geo');
invalid.calls[0](null,{status:200},'invalid JSON');
assert.match(invalid.results[0], /格式异常/);
const services = run('services');
services.calls[1](null,{status:403},'');
services.calls[2]('offline');
services.expire();
services.calls[0](null,{status:200},'');
assert.equal(services.results.length,1);
assert.match(services.results[0], /超时.*403.*请求失败/);
assert.equal(run('route',{}).calls.length,0);
console.log('Node detection: offline tests passed');
