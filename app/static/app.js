const $=id=>document.getElementById(id);
let token="";
function headers(){return {"Authorization":"Bearer "+token,"Content-Type":"application/json"}}
async function api(path,options={}){const r=await fetch(path,{...options,headers:{...headers(),...(options.headers||{})}});if(!r.ok){let msg="HTTP "+r.status;try{msg=(await r.json()).detail||msg}catch{}throw new Error(msg)}return r}
function connected(on,msg){$("connection").textContent=on?"Conectado":"Desconectado";$("browserState").textContent=on?"Chromium ativo":"Não conectado";$("browserInfo").textContent=msg||"";$("connection").style.borderColor=on?"#347b62":"#35425d"}
function noVncUrl(){const u=new URL(window.location.href);if(u.hostname.includes("-7788.")){u.hostname=u.hostname.replace("-7788.","-6080.")}else{u.port="6080"}u.pathname="/vnc.html";u.search="?resize=scale";return u.toString()}
const remoteDesktop=noVncUrl();$("desktopFrame").src=remoteDesktop;$("novncLink").href=remoteDesktop;
async function refresh(){const r=await api("/api/status");const d=await r.json();connected(d.connected,d.title||"Sessão pronta");$("pageTitle").textContent=d.title||"Sem título";$("pageUrl").textContent=d.url||"";if(d.url&&d.url!=="about:blank")$("url").value=d.url}
$("connect").onclick=async()=>{token=$("token").value.trim();if(!token){alert("Informe o BROWSER_API_TOKEN configurado no .env.");return}try{await refresh()}catch(e){connected(false,e.message);alert(e.message)}};
$("nav").onsubmit=async e=>{e.preventDefault();try{const d=await (await api("/api/navigate",{method:"POST",body:JSON.stringify({url:$("url").value})})).json();$("pageTitle").textContent=d.title;$("pageUrl").textContent=d.url}catch(err){alert(err.message)}};
$("back").onclick=async()=>{try{await api("/api/back",{method:"POST"});await refresh()}catch(e){alert(e.message)}};
$("reload").onclick=async()=>{try{await api("/api/reload",{method:"POST"});await refresh()}catch(e){alert(e.message)}};
$("shot").onclick=async()=>{try{const r=await api("/api/screenshot");$("preview").src=URL.createObjectURL(await r.blob());$("preview").hidden=false}catch(e){alert(e.message)}};
