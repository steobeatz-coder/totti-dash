(function () {
  if ('serviceWorker' in navigator) addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); });
  var app = navigator.standalone || matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches;
  var touch = matchMedia('(pointer:coarse)').matches;
  if (app || !touch) return;
  var ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var ev = null;
  addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); ev = e; });
  document.addEventListener('DOMContentLoaded', function () {
    var d = document.createElement('div');
    d.id = 'installa';
    d.innerHTML = '<style>#installa{position:fixed;inset:0;z-index:20;background:#1a0512;color:#fff3d0;font:16px/1.45 -apple-system,system-ui,sans-serif;overflow:auto;touch-action:auto;display:flex}#installa>div{margin:auto;max-width:440px;padding:16px 24px;text-align:center}#installa img{width:72px;height:72px;border-radius:16px}#installa h1{font-size:22px;color:#ffd94a;margin:8px 0}#installa ol{text-align:left;padding-left:22px;margin:10px 0}#installa li{margin:5px 0}#installa button{font:bold 17px system-ui;border:0;border-radius:12px;padding:13px 20px;margin:5px;background:#f7b41c;color:#5a0a18}#installa .b{background:#a3172b;color:#fff}</style>' +
      '<div><img src="icon-192.png" alt=""><h1>Installa Totti Dash 2027</h1>' +
      (ios ? '<ol><li>Tocca <b>Condividi</b> (il quadrato con la freccia in su)</li><li>Scorri e tocca <b>Aggiungi alla schermata Home</b></li><li>Tocca <b>Aggiungi</b> e apri il gioco dalla nuova icona</li></ol>' :
        '<p>Mettilo tra le tue app, si apre a tutto schermo.</p><button id="ins">INSTALLA</button>') +
      '<button id="dopo" class="b">Gioca senza installare</button></div>';
    document.body.appendChild(d);
    document.getElementById('dopo').onclick = function () { d.remove(); };
    var b = document.getElementById('ins');
    if (b) b.onclick = function () { if (ev) { ev.prompt(); ev = null; } else { b.textContent = 'Menu del browser > Installa app'; } };
  });
})();
