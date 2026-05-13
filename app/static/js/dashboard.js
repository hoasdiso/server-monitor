/* 仪表盘图 + 折线趋势图 */

function makeGauge(domId, name, color) {
  const chart = echarts.init(document.getElementById(domId));
  const opt = {
    series: [{
      type: 'gauge',
      radius: '90%',
      progress: { show: true, width: 10 },
      axisLine: { lineStyle: { width: 10 } },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false },
      detail: { show: false },
      pointer: { show: false },
      itemStyle: { color },
      data: [{ value: 0, name }],
    }],
  };
  chart.setOption(opt);
  return chart;
}

function makeLine(domId, color) {
  const chart = echarts.init(document.getElementById(domId));
  const opt = {
    tooltip: { trigger: 'axis', formatter: p => `${p[0].axisValue}<br/>${p[0].value}%` },
    grid: { left: 40, right: 10, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: [], axisLabel: { fontSize: 11 } },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value}%' } },
    series: [{ type: 'line', smooth: true, data: [], itemStyle: { color }, areaStyle: { opacity: 0.15 } }],
  };
  chart.setOption(opt);
  return chart;
}

const gCpu  = makeGauge('chartCpu',  'CPU',  '#3498db');
const gMem  = makeGauge('chartMem',  '内存', '#2ecc71');
const gDisk = makeGauge('chartDisk', '磁盘', '#e67e22');
const gNet  = makeGauge('chartNet',  '发送', '#9b59b6');

const lCpu  = makeLine('chartCpuTrend', '#3498db');
const lMem  = makeLine('chartMemTrend', '#2ecc71');

function formatBytes(b) {
  if (b >= 1048576)  return (b / 1048576).toFixed(1) + ' MB/s';
  if (b >= 1024)     return (b / 1024).toFixed(1) + ' KB/s';
  return b.toFixed(0) + ' B/s';
}

function setGauge(chart, val) {
  chart.setOption({ series: [{ data: [{ value: +val.toFixed(1) }] }] });
}

async function refreshLatest() {
  try {
    const r = await fetch('/api/metrics/latest');
    if (!r.ok) return;
    const d = await r.json();

    setGauge(gCpu,  d.cpu_percent);
    setGauge(gMem,  d.mem_percent);
    setGauge(gDisk, d.disk_percent);

    const netMbps = (d.net_sent_speed + d.net_recv_speed) / 1048576;
    const netPct  = Math.min(100, netMbps * 10);
    setGauge(gNet, netPct);

    document.getElementById('valCpu').textContent  = d.cpu_percent.toFixed(1) + '%';
    document.getElementById('valMem').textContent  = d.mem_percent.toFixed(1) + '%';
    document.getElementById('valDisk').textContent = d.disk_percent.toFixed(1) + '%';
    document.getElementById('valNet').textContent  =
      '↑' + formatBytes(d.net_sent_speed) + ' / ↓' + formatBytes(d.net_recv_speed);

    document.getElementById('lastUpdate').textContent =
      '上次更新：' + new Date(d.collected_at + 'Z').toLocaleTimeString('zh-CN');
  } catch (e) {
    console.error('刷新最新数据失败', e);
  }
}

async function refreshTrend() {
  try {
    const r = await fetch('/api/metrics/history?minutes=60');
    if (!r.ok) return;
    const data = await r.json();

    const times = data.map(d => new Date(d.collected_at + 'Z').toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }));
    const cpu   = data.map(d => +d.cpu_percent.toFixed(1));
    const mem   = data.map(d => +d.mem_percent.toFixed(1));

    lCpu.setOption({ xAxis: { data: times }, series: [{ data: cpu }] });
    lMem.setOption({ xAxis: { data: times }, series: [{ data: mem }] });
  } catch (e) {
    console.error('刷新趋势数据失败', e);
  }
}

async function checkAlerts() {
  try {
    const r = await fetch('/api/alerts?status=triggered&limit=1');
    if (!r.ok) return;
    const data = await r.json();
    const banner = document.getElementById('criticalBanner');
    if (data.length > 0) {
      banner.classList.remove('d-none');
      document.getElementById('criticalBannerText').textContent =
        `存在 ${data.length} 条活跃告警 — ${data[0].message}`;
    } else {
      banner.classList.add('d-none');
    }
  } catch (e) {}
}

(async () => {
  await refreshLatest();
  await refreshTrend();
  await checkAlerts();
})();

setInterval(refreshLatest, 5000);
setInterval(refreshTrend,  30000);
setInterval(checkAlerts,   10000);
