// Loon Generic. Keep the selected node's address local; remote endpoints see the exit IP.
(function () {
  const params = (typeof $environment !== 'undefined' && $environment.params) || {};
  const info = params.nodeInfo || {};
  const node = info.name || params.node || params.policyGroup;
  const mode = typeof $argument === 'string' ? $argument : '';
  const escape = value => String(value).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  let finished = false;
  function finish(lines) {
    if (finished) return;
    finished = true;
    $done({title: '节点检测', htmlMessage: lines.map(escape).join('<br>')});
  }
  if (!node || typeof node !== 'string') return finish(['请在节点列表长按具体节点运行。']);
  const title = ['节点  ' + node];
  const trace = 'https://www.cloudflare.com/cdn-cgi/trace';
  const services = [
    ['ChatGPT', 'https://chatgpt.com/cdn-cgi/trace'],
    ['YouTube Premium', 'https://www.youtube.com/premium'],
    ['Netflix', 'https://www.netflix.com/']
  ];
  let tasks;
  if (mode === 'route') {
    title.push('配置入口  ' + (info.address || '未提供') + (info.port ? ':' + info.port : ''));
    tasks = [['出口', trace]];
  } else if (mode === 'geo') {
    tasks = [['位置', 'https://ipwho.is/']];
  } else if (mode === 'services') {
    tasks = services;
    title.push('HTTP 状态只表示可达性，不能确认账户权益或片库。');
  } else return finish(['未知检测项目']);
  const lines = tasks.map(task => task[0] + '  超时');
  let pending = tasks.length;
  const timer = setTimeout(() => finish(title.concat(lines)), 14500);
  function describe(label, error, response, data) {
    if (error || !response) return '请求失败';
    const status = Number(response.status || response.statusCode);
    if (status !== 200) return 'HTTP ' + (status || '未知');
    if (label === '位置') {
      const geo = JSON.parse(data);
      if (geo.success !== true || !geo.ip) return '无位置数据';
      const net = geo.connection || {};
      return [geo.ip, geo.country, geo.region, geo.city, net.asn && 'AS' + net.asn, net.isp].filter(Boolean).join(' · ');
    }
    const country = (/^loc=([A-Z]{2})\s*$/m.exec(data) || [])[1];
    if (label === '出口') {
      const ip = (/^ip=([\da-fA-F:.]+)\s*$/m.exec(data) || [])[1];
      return ip ? ip + ' · ' + (country || '未知地区') : '未取得出口地址';
    }
    return 'HTTP 200' + (country ? ' · ' + country : '');
  }
  tasks.forEach(([label, url], index) => {
    const start = Date.now();
    let received = false;
    function receive(error, response, data) {
      if (finished || received) return;
      received = true;
      let text;
      try { text = describe(label, error, response, data); }
      catch (_) { text = '响应格式异常'; }
      lines[index] = label + '  ' + text + ' (' + (Date.now() - start) + ' ms)';
      if (--pending === 0) {
        clearTimeout(timer);
        finish(title.concat(lines));
      }
    }
    try { $httpClient.get({url, node, timeout: 10, 'auto-redirect': false}, receive); }
    catch (_) { receive(true); }
  });
})();
