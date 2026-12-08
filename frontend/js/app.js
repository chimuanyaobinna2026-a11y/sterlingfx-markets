const API = window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost"
    ? "http://127.0.0.1:8000/api"
    : "/api";
let token = localStorage.getItem("sfx_demo_token") || "";
let currentUser = null, orderSide = "BUY", marketList = [], currentFilter = "All", authMode = "login";
const $ = id => document.getElementById(id);
const cash = n => "$" + Number(n||0).toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2});
const esc = s => String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function api(path, options={}) {
  const headers={"Content-Type":"application/json",...(options.headers||{})};
  if(token) headers.Authorization="Bearer "+token;
  const response=await fetch(API+path,{...options,headers});
  const data=await response.json().catch(()=>({detail:"Unexpected server response."}));
  if(!response.ok) throw new Error(data.detail||"Request failed.");
  return data;
}
function message(id,text,error=false){$(id).textContent=text;$(id).style.color=error?"#cb5961":"#138a64";}
function setAuthUI(){
  $("authBtn").textContent=currentUser?"Sign out":"Sign in";
  $("sideName").textContent=currentUser?currentUser.name:"Guest trader";
  $("sideEmail").textContent=currentUser?currentUser.email:"Not signed in";
  $("avatar").textContent=currentUser?currentUser.name.charAt(0).toUpperCase():"G";
}
async function loadMarkets(){
  const data = await api("/markets");
marketList = Array.isArray(data) ? data : (data.markets || []);
  $("symbol").innerHTML=marketList.map(m=>`<option value="${esc(m.symbol)}">${esc(m.symbol)} — ${esc(m.name)}</option>`).join("");
  renderMarkets(); updateEstimate();
}
function renderMarkets(){
  const rows=marketList.filter(m=>currentFilter==="All"||m.category===currentFilter);
  $("marketRows").innerHTML=rows.map(m=>`<tr><td><div class="asset"><span class="coin">${esc(m.symbol.slice(0,2))}</span><span><b>${esc(m.symbol)}</b><small>${esc(m.name)}</small></span></div></td><td>${m.price<10?m.price.toFixed(4):cash(m.price)}</td><td class="${m.change>=0?"up":"down"}">${m.change>0?"+":""}${m.change.toFixed(2)}%</td><td><button class="tiny-btn" data-trade="${esc(m.symbol)}">Trade</button></td></tr>`).join("");
  $("marketRows").querySelectorAll("[data-trade]").forEach(b=>b.addEventListener("click",()=>{$("symbol").value=b.dataset.trade;updateEstimate();$("trade").scrollIntoView({behavior:"smooth"});}));
}
function updateEstimate(){
  const m=marketList.find(x=>x.symbol===$("symbol").value), amount=Number($("notional").value);
  $("estimate").textContent=m&&amount>0?(amount/m.price).toFixed(8)+" "+m.symbol:"—";
}
async function refreshAccount(){
  if(!token){$("cashBalance").textContent=cash(10000);$("portfolioValue").textContent=cash(0);$("openAssets").textContent="0";$("positionsRows").innerHTML='<tr><td colspan="4" class="empty">Sign in to view your demo portfolio.</td></tr>';$("activityRows").innerHTML='<tr><td colspan="5" class="empty">Sign in to view activity.</td></tr>';$("positionCount").textContent="0 positions";return;}
  try{
    const p=await api("/portfolio");
    $("cashBalance").textContent=cash(p.cash_balance);$("portfolioValue").textContent=cash(p.market_value);$("openAssets").textContent=p.positions.length;$("positionCount").textContent=p.positions.length+" positions";
    $("positionsRows").innerHTML=p.positions.length?p.positions.map(x=>`<tr><td><b>${esc(x.symbol)}</b><small>${esc(x.name)}</small></td><td>${Number(x.quantity).toFixed(8)}</td><td>${cash(x.avg_entry)}</td><td>${cash(x.market_value)}</td></tr>`).join(""):'<tr><td colspan="4" class="empty">No holdings yet. Place a demo buy order to get started.</td></tr>';
    const a=await api("/activity");
    $("activityRows").innerHTML=a.orders.length?a.orders.map(o=>`<tr><td>${new Date(o.created_at).toLocaleString()}</td><td>${esc(o.symbol)}</td><td class="${o.side==="BUY"?"up":"down"}">${esc(o.side)}</td><td>${cash(o.notional)}</td><td>${esc(o.status)}</td></tr>`).join(""):'<tr><td colspan="5" class="empty">No demo orders yet.</td></tr>';
  }catch(e){message("orderMessage",e.message,true);logout(false);}
}
function openAuth(mode="login"){
  authMode=mode;$("authModal").classList.remove("hidden");$("authMessage").textContent="";
  document.querySelectorAll(".auth-tab").forEach(b=>b.classList.toggle("active",b.dataset.auth===mode));
  $("nameField").classList.toggle("hidden",mode!=="register");
  $("fullName").required=mode==="register";
  $("modalTitle").textContent=mode==="login"?"Welcome back":"Create your demo account";
  $("modalSub").textContent=mode==="login"?"Sign in to access your demo portfolio.":"Start with $10,000 in virtual demo credits.";
  $("authSubmit").textContent=mode==="login"?"Sign in →":"Create demo account →";
}
function logout(show=true){token="";currentUser=null;localStorage.removeItem("sfx_demo_token");setAuthUI();refreshAccount();if(show)openAuth("login");}
$("authBtn").addEventListener("click",()=>currentUser?logout(false):openAuth("login"));
$("closeModal").addEventListener("click",()=>$("authModal").classList.add("hidden"));
$("authModal").addEventListener("click",e=>{if(e.target===$("authModal"))$("authModal").classList.add("hidden");});
document.querySelectorAll(".auth-tab").forEach(b=>b.addEventListener("click",()=>openAuth(b.dataset.auth)));
$("authForm").addEventListener("submit",async e=>{
  e.preventDefault();message("authMessage","Please wait…");
  try{
    const payload={email:$("email").value,password:$("password").value};
    if(authMode==="register")payload.name=$("fullName").value;
    const data=await api(authMode==="register"?"/auth/register":"/auth/login",{method:"POST",body:JSON.stringify(payload)});
    token=data.token;currentUser=data.user;localStorage.setItem("sfx_demo_token",token);setAuthUI();$("authModal").classList.add("hidden");$("password").value="";await refreshAccount();
  }catch(err){message("authMessage",err.message,true);}
});
document.querySelectorAll("[data-side]").forEach(b=>b.addEventListener("click",()=>{orderSide=b.dataset.side;document.querySelectorAll("[data-side]").forEach(x=>x.classList.toggle("active",x===b));$("orderSubmit").textContent=`Simulate ${orderSide.toLowerCase()} order →`;}));
$("orderForm").addEventListener("submit",async e=>{
  e.preventDefault();if(!token){openAuth("login");message("authMessage","Sign in or create a demo account to place demo orders.");return;}
  const payload={symbol:$("symbol").value,side:orderSide,notional:Number($("notional").value)};
  try{const result=await api("/orders",{method:"POST",body:JSON.stringify(payload)});message("orderMessage",result.message);await refreshAccount();}
  catch(err){message("orderMessage",err.message,true);}
});
$("symbol").addEventListener("change",updateEstimate);$("notional").addEventListener("input",updateEstimate);
$("filters").addEventListener("click",e=>{const b=e.target.closest("[data-filter]");if(!b)return;currentFilter=b.dataset.filter;document.querySelectorAll(".filter").forEach(x=>x.classList.toggle("active",x===b));renderMarkets();});
$("menuBtn").addEventListener("click",()=>$("sidebar").classList.toggle("open"));
async function start(){
  try{await loadMarkets();if(token){try{currentUser=await api("/me");}catch{logout(false);}}setAuthUI();await refreshAccount();}
  catch(e){$("marketRows").innerHTML=`<tr><td colspan="4">Could not connect to the local API. Start the server using the README instructions.</td></tr>`;console.error(e);}
}
start();document.querySelectorAll(".chart-period").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".chart-period").forEach((item) => {
      item.classList.remove("active");
    });

    button.classList.add("active");
  });
});

setInterval(() => {
  loadMarkets();
}, 60000);
