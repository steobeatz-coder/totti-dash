"""Impacchetta la versione browser in un solo file .html che si apre con doppio clic."""
import gzip,base64,re,sys
W=(sys.argv[2] if len(sys.argv)>2 else 'build/web/');h=open(W+'index.html').read();js=open(W+'index.js').read()
for x in('<link rel="manifest" href="manifest.json">','<script src="app.js"></script>'):h=h.replace(x,'')
h=re.sub(r'<link[^>]*rel="(?:icon|apple-touch-icon)"[^>]*>','',h)
b=lambda p:base64.b64encode(gzip.compress(open(W+p,'rb').read(),9)).decode()
img='data:image/png;base64,'+base64.b64encode(open(W+'index.png','rb').read()).decode()
F={'index.wasm':'application/wasm','index.pck':'application/octet-stream','index.audio.worklet.js':'text/javascript','index.audio.position.worklet.js':'text/javascript'}
data=''.join(f'<script type="text/plain" id="f:{k}">{b(k)}</script>\n' for k in F)
boot='''<script>(function(){var T=%s,C={};
function get(n){return C[n]||(C[n]=fetch0('data:application/octet-stream;base64,'+document.getElementById('f:'+n).textContent).then(function(r){return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}).then(function(a){return new Blob([a],{type:T[n]})}))}
function name(u){u=String(u&&u.url||u).split('?')[0].split('/').pop();return T[u]?u:null}
var fetch0=window.fetch.bind(window);window.fetch=function(u,o){var n=name(u);return n?get(n).then(function(b){return new Response(b,{status:200,headers:{'Content-Type':T[n],'Content-Length':String(b.size)}})}):fetch0(u,o)};
var A=window.AudioWorklet&&AudioWorklet.prototype,m=A&&A.addModule;if(m)A.addModule=function(u,o){var n=name(u),s=this;return n?get(n).then(function(b){return b.text().then(function(x){return m.call(s,'data:text/javascript;charset=utf-8,'+encodeURIComponent(x),o)})}):m.call(s,u,o)};
})();</script>'''%str(F)
assert '<script src="index.js"></script>' in h
h=h.replace('<script src="index.js"></script>',data+boot+'<script>'+js.replace('</script','<\\/script')+'</script>').replace('src="index.png"','src="'+img+'"')
open(sys.argv[1],'w').write(h);print(len(h)//1048576,'MB')
