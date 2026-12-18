(()=>{
"use strict";
const $=id=>document.getElementById(id);
const money=n=> (n<0?"−":"+")+"$"+Math.abs(n).toLocaleString("en-US",{minimumFractionDigits:1,maximumFractionDigits:1})+"B";
const num=n=>Number(n).toLocaleString("en-US",{maximumFractionDigits:2,minimumFractionDigits:2});
const documentDate="2026-12-17";
const snapshot=[
 {name:"S&P 500",region:"United States",symbol:"SP:SPX",close:7196.60,pct:3.2,source:"AP",url:"https://apnews.com/article/b2472dc7c7411c261a8b7c7834f58d33"},
 {name:"Nasdaq Composite",region:"United States",symbol:"NASDAQ:IXIC",close:24420.18,pct:4.1,source:"AP",url:"https://apnews.com/article/b2472dc7c7411c261a8b7c7834f58d33"},
 {name:"STOXX Europe 600",region:"Europe",symbol:"TVC:SXXP",close:636.55,pct:1.2,source:"Reuters",url:"https://www.reuters.com/markets/europe/european-shares-rebound-tech-boost-ahead-ecb-decision-2026-12-17/"},
 {name:"Hang Seng",region:"Hong Kong",symbol:"TVC:HSI",close:21872,pct:-0.4,source:"RTHK",url:"https://news.rthk.hk/rthk/en/component/k2/1881898-20261217.htm?archive_date=2026-12-17"},
 {name:"Dow Jones Industrial",region:"United States",symbol:"DJ:DJI",close:48973.79,pct:2.2,source:"AP",url:"https://apnews.com/article/b2472dc7c7411c261a8b7c7834f58d33"},
 {name:"Russell 2000",region:"United States",symbol:"TVC:RUT",close:2667.86,pct:2.3,source:"AP",url:"https://apnews.com/article/b2472dc7c7411c261a8b7c7834f58d33"},
 {name:"Shanghai Composite",region:"China",symbol:"SSE:000001",close:3616,pct:-0.17,source:"RTHK",url:"https://news.rthk.hk/rthk/en/component/k2/1881898-20261217.htm?archive_date=2026-12-17"}
];
const assetGroups={
 Equities:[["FOREXCOM:SPXUSD","S&P 500 CFD (indicative)"],["FOREXCOM:NSXUSD","Nasdaq 100 CFD (indicative)"],["SP:SPX","S&P 500"],["NASDAQ:IXIC","Nasdaq Composite"],["DJ:DJI","Dow Jones"],["TVC:RUT","Russell 2000"],["TVC:SXXP","STOXX Europe 600"],["XETR:DAX","DAX"],["TVC:UKX","FTSE 100"],["TVC:NI225","Nikkei 225"],["TVC:HSI","Hang Seng"],["SSE:000001","Shanghai Composite"],["NSE:NIFTY","Nifty 50"],["BMFBOVESPA:IBOV","Bovespa"],["TSX:TSX","TSX Composite"]],
 Rates:[["TVC:US02Y","U.S. 2Y yield"],["TVC:US10Y","U.S. 10Y yield"],["TVC:US30Y","U.S. 30Y yield"],["TVC:DE10Y","Germany 10Y yield"],["TVC:GB10Y","U.K. 10Y yield"],["TVC:JP10Y","Japan 10Y yield"],["TVC:BR10Y","Brazil 10Y yield"],["NASDAQ:TLT","U.S. long bonds ETF"],["AMEX:LQD","U.S. IG credit ETF"],["AMEX:HYG","U.S. high yield ETF"]],
 FX:[["TVC:DXY","U.S. Dollar Index"],["FX:EURUSD","EUR / USD"],["FX:GBPUSD","GBP / USD"],["FX:USDJPY","USD / JPY"],["FX:USDCAD","USD / CAD"],["FX:USDCHF","USD / CHF"],["FX:AUDUSD","AUD / USD"],["FX:USDMXN","USD / MXN"],["FX_IDC:USDCNY","USD / CNY"],["FX_IDC:USDBRL","USD / BRL"]],
 Commodities:[["TVC:GOLD","Gold spot"],["TVC:SILVER","Silver spot"],["TVC:USOIL","WTI crude"],["TVC:UKOIL","Brent crude"],["NYMEX:NG1!","Natural gas futures"],["COMEX:HG1!","Copper futures"],["CBOT:ZC1!","Corn futures"],["CBOT:ZW1!","Wheat futures"]],
 Crypto:[["COINBASE:BTCUSD","Bitcoin"],["COINBASE:ETHUSD","Ethereum"],["COINBASE:SOLUSD","Solana"],["COINBASE:XRPUSD","XRP"]],
 ETFs:[["AMEX:SPY","U.S. large cap"],["NASDAQ:QQQ","Nasdaq 100"],["AMEX:VEA","Developed ex-U.S."],["AMEX:VWO","Emerging markets"],["AMEX:VGK","Europe"],["AMEX:EWJ","Japan"],["AMEX:FXI","China large cap"],["AMEX:INDA","India"],["AMEX:EWZ","Brazil"],["AMEX:EWW","Mexico"],["AMEX:GLD","Gold"],["AMEX:AGG","U.S. aggregate bonds"],["AMEX:EMB","EM USD bonds"]]
};
const allSymbols=Object.values(assetGroups).flat();
const groupNames={Equities:"Global equities",Rates:"Sovereign yields & credit",FX:"Foreign exchange",Commodities:"Global commodities",Crypto:"Digital assets",ETFs:"Regional & cross-asset ETFs"};
const tic=[
 {month:"May",period:"2026-05",net:132.2,private:172,official:-39.9,release:"2026-07-14",url:"https://home.treasury.gov/news/press-releases/sb0561"},
 {month:"Jun",period:"2026-06",net:133.5,private:85,official:48.4,release:"2026-08-17",url:"https://home.treasury.gov/news/press-releases/sb0606"},
 {month:"Jul",period:"2026-07",net:83.7,private:73.5,official:10.2,release:"2026-09-16",url:"https://home.treasury.gov/news/press-releases/sb0631"},
 {month:"Aug",period:"2026-08",net:199.8,private:178.5,official:21.3,release:"2026-10-16",url:"https://home.treasury.gov/news/press-releases/sb0662"},
 {month:"Sep",period:"2026-09",net:261,private:267,official:-6,release:"2026-11-18",url:"https://home.treasury.gov/news/press-releases/sb0693"},
 {month:"Oct",period:"2026-10",net:19.1,private:38.6,official:-19.5,release:"2026-12-15",url:"https://home.treasury.gov/news/press-releases/sb0712"}
];
const regionMeta=[["EAS","East Asia & Pacific"],["NAC","North America"],["ECS","Europe & Central Asia"],["LCN","Latin America & Caribbean"],["MEA","Middle East & North Africa*"],["SSF","Sub-Saharan Africa"],["SAS","South Asia"]];
const countries=[
 ["USA","United States","North America",307.018],["CAN","Canada","North America",70.13432239],["MEX","Mexico","Latin America",44.58181537],["BRA","Brazil","Latin America",77.67616291],["ARG","Argentina","Latin America",4.36172863],["CHL","Chile","Latin America",14.51336616],["COL","Colombia","Latin America",11.57114377],
 ["DEU","Germany","Europe",95.19085368],["GBR","United Kingdom","Europe",37.58883151],["FRA","France","Europe",61.09517037],["ESP","Spain","Europe",28.60538535],["ITA","Italy","Europe",.88291484],["IRL","Ireland","Europe",74.99971912],["BEL","Belgium","Europe",-28.78911192],["AUT","Austria","Europe",-11.6810415],["HUN","Hungary","Europe",-69.93824671],["LUX","Luxembourg","Europe",-33.05765513],["POL","Poland","Europe",20.94],["SWE","Sweden","Europe",17.25892413],
 ["CHN","China","Asia Pacific",79.97986565],["HKG","Hong Kong SAR, China","Asia Pacific",120.98485901],["SGP","Singapore","Asia Pacific",159.08776626],["JPN","Japan","Asia Pacific",45.80572109],["KOR","South Korea","Asia Pacific",15.8041],["AUS","Australia","Asia Pacific",37.438451],["IDN","Indonesia","Asia Pacific",22.69815841],["VNM","Vietnam","Asia Pacific",21.99],["MYS","Malaysia","Asia Pacific",21.61881697],["THA","Thailand","Asia Pacific",18.52524185],
 ["IND","India","South Asia",40.79169337],["BGD","Bangladesh","South Asia",1.78453961],["ARE","United Arab Emirates","Middle East & Africa",48.24343091],["SAU","Saudi Arabia","Middle East & Africa",32.62809519],["EGY","Egypt","Middle East & Africa",15.4527],["ISR","Israel","Middle East & Africa",26.2421],["KEN","Kenya","Middle East & Africa",1.11078969]
];
const regionSnapshot=[577.91955116,376.97258884,322.36770743,276.31119657,155.1878572,46.91813171,44.52932247];
const wbCodes={fdi:"BX.KLT.DINV.CD.WD",equity:"BX.PEF.TOTL.CD.WD"};
let wb={fdi:[...countries.map(c=>({id:c[0],year:"2025",value:c[3]})),...regionMeta.map((c,i)=>({id:c[0],year:"2025",value:regionSnapshot[i]})),{id:"WLD",year:"2025",value:1800.20635538}],equity:[{id:"ARG",year:"2025",value:-1.41800917},{id:"AUS",year:"2025",value:18.93990935},{id:"AUT",year:"2025",value:2.79736119},{id:"BEL",year:"2025",value:4.80006360},{id:"BGD",year:"2025",value:-.01042877}]};
let wbMode={fdi:"2025 verified source snapshot",equity:"2025 partial source snapshot"},fx=[],asset="Equities",selectedSymbol="FOREXCOM:SPXUSD",view="overview",sortKey="value",descending=true,toastTimer,fetching=false,widgetSerial=0,wbRequest=0;
const tvURL=s=>"https://www.tradingview.com/symbols/"+s.replace(":","-").replace("!","")+"/";
function toast(msg){$("toast").textContent=msg;$("toast").classList.add("show");clearTimeout(toastTimer);toastTimer=setTimeout(()=>$("toast").classList.remove("show"),3500)}
function escapeHTML(x){return String(x).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function renderSnapshot(){
 $("snapshot").innerHTML=snapshot.slice(0,4).map(s=>`<button class="metric" data-symbol="${s.symbol}" aria-label="Chart ${s.name}"><div class="metric-top"><span>${s.name}</span><span class="region">${s.region}</span></div><b>${num(s.close)}</b><div class="metric-bottom"><span class="change ${s.pct>=0?"positive":"negative"}">${s.pct>=0?"+":""}${s.pct}%</span><small>Close · ${s.source}</small></div></button>`).join("");
 $("snapshotTable").innerHTML=snapshot.map(s=>`<tr><td><button class="text-button" data-symbol="${s.symbol}">${s.name}</button></td><td>${s.region}</td><td>${num(s.close)}</td><td class="${s.pct>=0?"positive":"negative"}">${s.pct>=0?"+":""}${s.pct}%</td><td><a href="${s.url}" target="_blank" rel="noopener">${s.source}</a></td></tr>`).join("");
}
function updateClocks(){
 const d=new Date();
 $("clock").textContent=d.toLocaleTimeString("en-GB",{timeZone:"UTC",hour:"2-digit",minute:"2-digit",second:"2-digit"})+" UTC";
 $("today").textContent=d.toLocaleDateString("en-US",{weekday:"short",month:"short",day:"numeric",year:"numeric"});
 const sessions=[["New York","America/New_York",[[570,960]]],["London","Europe/London",[[480,990]]],["Tokyo","Asia/Tokyo",[[540,690],[750,930]]],["Hong Kong","Asia/Hong_Kong",[[570,720],[780,960]]]];
 $("sessions").innerHTML=sessions.map(([name,tz,windows])=>{
 const parts=Object.fromEntries(new Intl.DateTimeFormat("en-US",{timeZone:tz,weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).formatToParts(d).map(p=>[p.type,p.value]));
 const m=+parts.hour*60+ +parts.minute;
 const open= !["Sat","Sun"].includes(parts.weekday)&&windows.some(([a,b])=>m>=a&&m<b);
 return `<div class="session" title="Indicative regular trading hours; holidays and special closures are not accounted for"><span class="session-name">${name}</span><span class="session-time">${parts.hour}:${parts.minute}</span><span class="session-status ${open?"open":""}">${open?"Session":"Off hours"}</span></div>`
 }).join("");
}
function renderBars(id,type="net"){
 const el=$(id),values=tic.map(t=>t[type]),min=Math.min(0,...values),max=Math.max(0,...values);
 const hi=Math.ceil(max/50)*50||50,lo=Math.floor(min/50)*50,span=hi-lo,zero=hi/span*100;
 const ticks=[hi,hi-span/3,hi-span*2/3,lo];
 el.innerHTML=`<div class="chart-axis">${ticks.map(v=>`<span>${v.toFixed(0)}</span>`).join("")}</div><div class="gridlines">${ticks.map(()=>"<span></span>").join("")}</div>`+tic.map((t,i)=>{
 const v=t[type],height=Math.abs(v)/span*100,top=v>=0?zero-height:zero;
 return `<div class="bar-column"><div class="bar-track"><div class="bar-fill ${i===tic.length-1?"latest":""} ${v<0?"down":""}" style="top:${top}%;height:${height}%" tabindex="0" aria-label="${t.month} ${money(v)}" title="${t.period}: ${money(v)}; published ${t.release}"></div><div class="bar-value" style="${v<0?"top:"+Math.min(92,top+height)+"%":"bottom:"+(100-top)+"%"}">${v.toFixed(1)}</div></div><div class="bar-label">${t.month}</div></div>`
 }).join("");
}
function renderBreakdown(){
 $("ticBreakdown").innerHTML=[["Net foreign purchases of long-term U.S. securities",-29.1],["Private foreign net purchases of long-term U.S. securities",-28.9],["Official foreign net purchases of long-term U.S. securities",-.1],["U.S. residents’ net purchases of long-term foreign securities",-15.4],["Adjusted net foreign purchases of long-term securities",-13.7]].map(([label,v])=>`<div class="split"><span>${label}</span><b class="${v>=0?"positive":"negative"}">${money(v)}</b></div>`).join("");
}
function formatBig(n){return Math.abs(n)>=1000?"$"+(n/1000).toFixed(2)+"T":"$"+n.toFixed(1)+"B"}
function renderRegions(){
 const worldRows=wb.fdi.filter(x=>x.id==="WLD").sort((a,b)=>+b.year- +a.year);
 const latest=worldRows[0]||{year:"2025",value:1800.20635538};
 const vals=regionMeta.map(([id,name])=>({name,value:wb.fdi.find(x=>x.id===id&&x.year===latest.year)?.value})).filter(x=>Number.isFinite(x.value)).sort((a,b)=>b.value-a.value);
 $("fdiYear").textContent=latest.year;$("worldFdi").textContent=formatBig(latest.value);$("worldFdi2").textContent=formatBig(latest.value);$("worldFdiPeriod").textContent=latest.year+" · World Bank";$("wbStatus").textContent=wbMode.fdi;
 const max=Math.max(1,...vals.map(x=>Math.abs(x.value)));
 $("regionalBars").innerHTML=vals.map(x=>`<div class="hbar-row"><span title="${x.name}">${x.name}</span><div class="hbar-track"><div class="hbar-fill" style="width:${Math.abs(x.value)/max*100}%;${x.value<0?"background:var(--red)":""}"></div></div><strong>${x.value<0?"−":""}$${Math.abs(x.value).toFixed(1)}B</strong></div>`).join("")+`<div class="muted">*World Bank regional definition includes Afghanistan and Pakistan in the current source.</div>`;
}
function renderFlowTable(rebuildYears=false){
 const metric=$("flowMetric").value,region=$("flowRegion").value;
 const data=wb[metric],ids=new Set(countries.map(c=>c[0]));
 const years=[...new Set(data.filter(x=>ids.has(x.id)).map(x=>x.year))].sort((a,b)=>b-a);
 if(rebuildYears){const prev=$("flowYear").value;$("flowYear").innerHTML=years.map(y=>`<option>${y}</option>`).join("");if(years.includes(prev))$("flowYear").value=prev}
 const year=$("flowYear").value;
 const list=countries.map(([id,name,geo])=>({id,name,geo,value:data.find(x=>x.id===id&&x.year===year)?.value})).filter(x=>Number.isFinite(x.value)&&(region==="all"||x.geo===region));
 list.sort((a,b)=>(sortKey==="name"?a.name.localeCompare(b.name):a.value-b.value)*(descending?-1:1));
 const max=Math.max(1,...list.map(x=>Math.abs(x.value)));
 $("flowRows").innerHTML=list.length?list.map(x=>`<tr><td><b>${x.name}</b></td><td>${x.geo}</td><td>${year}</td><td class="${x.value>=0?"positive":"negative"}">${money(x.value)}</td><td><div class="scale" aria-label="Relative magnitude"><i class="${x.value<0?"negative":""}" style="width:${Math.abs(x.value)/max*100}%"></i></div></td></tr>`).join(""):`<tr><td colspan="5" class="empty">No reported data available for this selection. Try another year or region.</td></tr>`;
 $("flowNote").textContent=wbMode[metric]+" · "+list.length+" economies shown · "+year+" observation year";
 $("wbLink").href="https://data.worldbank.org/indicator/"+wbCodes[metric];
}
function getCached(key){try{return JSON.parse(localStorage.getItem(key))}catch{return null}}
function cache(key,data){try{localStorage.setItem(key,JSON.stringify(data))}catch{}}
async function fetchJSON(url,timeout=9500){const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),timeout);try{const r=await fetch(url,{signal:controller.signal,cache:"no-store"});if(!r.ok)throw new Error("HTTP "+r.status);return await r.json()}finally{clearTimeout(timer)}}
function wbJsonp(url){return new Promise((resolve,reject)=>{
 const cb="wbResponse"+(++wbRequest),s=document.createElement("script");
 const cleanup=()=>{clearTimeout(t);delete window[cb];s.remove()};
 const t=setTimeout(()=>{cleanup();reject(new Error("World Bank timeout"))},12000);
 window[cb]=data=>{cleanup();resolve(data)};s.onerror=()=>{cleanup();reject(new Error("World Bank feed unavailable"))};
 s.src=url.replace("format=json","format=jsonP")+"&prefix="+cb;document.head.append(s)
 })}
async function renewWorldBank(metric){
 const ids=[...countries.map(c=>c[0]),...regionMeta.map(c=>c[0]),"WLD"];
 const url="https://api.worldbank.org/v2/country/"+ids.join(";")+"/indicator/"+wbCodes[metric]+"?format=json&date=2020:"+new Date().getFullYear()+"&per_page=500&source=2";
 let data;try{data=await fetchJSON(url)}catch{data=await wbJsonp(url)}
 if(!Array.isArray(data)||!Array.isArray(data[1]))throw new Error("Unexpected World Bank response");
 const items=data[1].filter(r=>Number.isFinite(r.value)&&ids.includes(r.countryiso3code)).map(r=>({id:r.countryiso3code,year:r.date,value:r.value/1e9}));
 if(!items.length)throw new Error("No flow data");
 // Keep the sourced snapshot's latest-year observations if an API response omits them; never treat missing data as zero.
 const fetchedKeys=new Set(items.map(x=>x.id+":"+x.year));
 wb[metric]=[...items,...wb[metric].filter(x=>!fetchedKeys.has(x.id+":"+x.year))];
 wbMode[metric]="World Bank API + verified snapshot where needed · retrieved "+new Date().toLocaleDateString("en-US");
 cache("cg-wb-"+metric,{data:wb[metric],time:new Date().toISOString()});
 if(metric==="fdi")renderRegions();renderFlowTable(true);
}
function renderFx(state=""){
 const curr={EUR:"Euro",GBP:"British pound",JPY:"Japanese yen",CHF:"Swiss franc",CAD:"Canadian dollar",MXN:"Mexican peso",CNY:"Chinese yuan",BRL:"Brazilian real"};
 if(!fx.length){$("fxDate").textContent="Unavailable";$("fxList").innerHTML='<div class="empty">Reference-rate feed is temporarily unavailable.<br><a href="https://frankfurter.dev/" target="_blank" rel="noopener">Open the official-source rates API</a></div>';return}
 const dates=[...new Set(fx.map(x=>x.date))].sort();
 $("fxDate").textContent=(state==="cached"?"Cached ":"")+(dates.at(-1)||"Daily");
 $("fxList").innerHTML=Object.entries(curr).map(([q,name])=>{const row=fx.find(x=>x.quote===q);return row?`<div class="fx-row"><div><b>USD / ${q}</b><small>${name}</small></div><strong>${row.rate.toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:4})}</strong><span>${row.date}</span></div>`:""}).join("");
}
async function renewFx(){
 const data=await fetchJSON("https://api.frankfurter.dev/v2/rates?base=USD&quotes=EUR,GBP,JPY,CHF,CAD,MXN,CNY,BRL");
 if(!Array.isArray(data))throw new Error("Unexpected rates");
 const items=data.filter(x=>typeof x.date==="string"&&typeof x.quote==="string"&&Number.isFinite(x.rate));
 if(!items.length)throw new Error("No reference rates");
 fx=items;cache("cg-fx",{data:fx,time:new Date().toISOString()});renderFx();
}
function embed(id,kind,settings,fallbackLink="https://www.tradingview.com/"){
 const parent=$(id);const serial=++widgetSerial;parent.dataset.widgetSerial=serial;
 const shell=document.createElement("div");shell.className="tradingview-widget-container";const child=document.createElement("div");child.className="tradingview-widget-container__widget";shell.appendChild(child);
 const copyright=document.createElement("div");copyright.className="tradingview-widget-copyright";copyright.innerHTML='<a href="https://www.tradingview.com/" target="_blank" rel="noopener nofollow">Market data by TradingView</a>';shell.appendChild(copyright);
 const script=document.createElement("script");script.type="text/javascript";script.async=true;script.src="https://s3.tradingview.com/external-embedding/embed-widget-"+kind+".js";script.textContent=JSON.stringify(settings);
 const fallback=()=>{if(parent.dataset.widgetSerial!=String(serial))return;parent.innerHTML=`<div class="widget-fallback"><strong>Provider feed unavailable</strong><span>Third-party data may be blocked, unavailable for this instrument, or temporarily offline.</span><a href="${fallbackLink}" target="_blank" rel="noopener">Open source chart or market data</a></div>`};
 script.onerror=fallback;parent.replaceChildren(shell);shell.appendChild(script);
 setTimeout(()=>{if(parent.dataset.widgetSerial==String(serial)&&!shell.querySelector("iframe"))fallback()},16000);
}
const baseChart={autosize:true,interval:"D",timezone:"Etc/UTC",theme:"dark",style:"1",locale:"en",allow_symbol_change:true,hide_side_toolbar:true,hide_top_toolbar:false,hide_legend:false,save_image:false,calendar:false,support_host:"https://www.tradingview.com",backgroundColor:"rgba(16,24,36,1)",gridColor:"rgba(38,50,68,0.55)"};
function chart(id,symbol){embed(id,"advanced-chart",{...baseChart,symbol},tvURL(symbol))}
function initTicker(){
 const symbols=[["TVC:GOLD","Gold"],["TVC:USOIL","WTI"],["COINBASE:BTCUSD","Bitcoin"],["COINBASE:ETHUSD","Ethereum"],["FX:EURUSD","EUR/USD"],["FX:USDJPY","USD/JPY"],["FOREXCOM:SPXUSD","S&P 500 CFD"],["FOREXCOM:NSXUSD","Nasdaq 100 CFD"]];
 embed("ticker","ticker-tape",{symbols:symbols.map(([proName,title])=>({proName,title})),showSymbolLogo:true,isTransparent:false,displayMode:"adaptive",colorTheme:"dark",theme:"dark",locale:"en"});
}
function populateSelect(el,items,sel){el.innerHTML=items.map(([sym,name])=>`<option value="${sym}" ${sym===sel?"selected":""}>${name}</option>`).join("")}
function setAsset(group,sym){
 if(!assetGroups[group])group="Equities";
 asset=group;selectedSymbol=assetGroups[group].some(a=>a[0]===sym)?sym:assetGroups[group][0][0];
 $("assetTabs").innerHTML=Object.keys(assetGroups).map(g=>`<button class="tab-button ${g===asset?"active":""}" data-asset="${g}">${g}</button>`).join("");
 $("assetTitle").textContent=groupNames[asset];
 $("symbolDescription").textContent=assetGroups[asset].find(x=>x[0]===selectedSymbol)?.[1]+" · chart by TradingView";
 populateSelect($("marketSymbol"),assetGroups[asset],selectedSymbol);
 renderWatchlist();
 chart("marketChart",selectedSymbol);$("chartSource").href=tvURL(selectedSymbol);
 embed("marketQuotes","market-quotes",{width:"100%",height:"100%",symbolsGroups:[{name:groupNames[asset],originalName:groupNames[asset],symbols:assetGroups[asset].map(([name,displayName])=>({name,displayName}))}],showSymbolLogo:true,isTransparent:true,colorTheme:"dark",locale:"en",backgroundColor:"#101824"});
}
function renderWatchlist(){$("watchlist").innerHTML=assetGroups[asset].map(([sym,name])=>`<button class="watch-button ${selectedSymbol===sym?"active":""}" data-chart="${sym}">${name}</button>`).join("")}
function chooseChart(sym){selectedSymbol=sym;$("marketSymbol").value=sym;$("symbolDescription").textContent=assetGroups[asset].find(x=>x[0]===sym)?.[1]+" · chart by TradingView";$("chartSource").href=tvURL(sym);renderWatchlist();chart("marketChart",sym)}
function showView(name,group,symbol){
 if(!document.getElementById(name)?.classList.contains("view"))return;
 const prior=view;view=name;document.querySelectorAll(".view").forEach(e=>e.classList.toggle("hidden",e.id!==name));
 document.querySelectorAll("#nav .nav-item").forEach(e=>e.classList.toggle("active",e.dataset.view===name));
 document.querySelectorAll("#assetnav .nav-item").forEach(e=>e.classList.toggle("active",name==="markets"&&e.dataset.asset===(group||asset)));
 $("crumb").textContent=({overview:"Overview",markets:"Markets",flows:"Capital flows",macro:"Macro & calendar",sources:"Data sources"})[name];
 $("sidebar").classList.remove("open");
 if(name==="markets"){setAsset(group||asset,symbol||(group&&group!==asset?null:selectedSymbol));document.querySelectorAll("#assetnav .nav-item").forEach(e=>e.classList.toggle("active",e.dataset.asset===asset))}
 if(name==="overview"&&(prior!==name||!$("overviewChart").querySelector("iframe")))chart("overviewChart",$("overviewSymbol").value);
 if(name==="flows"){renderFlowTable(true);renderBars("ticDetail",$("ticType").value)}
 if(name==="macro"&&!$("calendar").querySelector("iframe"))embed("calendar","events",{colorTheme:"dark",isTransparent:true,width:"100%",height:"100%",locale:"en",importanceFilter:"0,1",countryFilter:"us,eu,gb,jp,cn,ca,au,in,br,mx"}, "https://www.tradingview.com/economic-calendar/");
 history.replaceState(null,"",location.pathname+location.search+(name==="overview"?"":"#"+name));
 if(prior!==name){document.querySelector(".dashboard-wrap").scrollIntoView({behavior:"instant",block:"start"})}
}
async function refreshAll(manual=false){
 if(fetching)return;fetching=true;$("refreshIcon").classList.add("busy");
 if(manual){initTicker();if(view==="overview")chart("overviewChart",$("overviewSymbol").value);if(view==="markets")setAsset(asset,selectedSymbol)}
 const p=await Promise.allSettled([renewFx(),renewWorldBank("fdi"),renewWorldBank("equity")]);
 if(p[0].status==="rejected")renderFx(fx.length?"cached":"");
 for(const [i,m] of [[1,"fdi"],[2,"equity"]])if(p[i].status==="rejected"&&!wbMode[m].includes("unavailable")){wbMode[m]+=" · API unavailable"}
 renderRegions();renderFlowTable(true);fetching=false;$("refreshIcon").classList.remove("busy");
 if(manual)toast(p.some(x=>x.status==="rejected")?"Refresh complete. Some external feeds are unavailable; sourced snapshots retained.":"Updated reference rates and investment statistics.");
}
function exportData(){
 const rows=[["dataset","observation_period","measure","economy_or_asset","value","unit","source","release_or_observation_date"]];
 snapshot.forEach(s=>{rows.push(["market close snapshot",documentDate,"close",s.name,s.close,"index points",s.url,documentDate]);rows.push(["market close snapshot",documentDate,"daily change",s.name,s.pct,"percent",s.url,documentDate])});
 tic.forEach(t=>["net","private","official"].forEach(m=>rows.push(["TIC initial release",t.period,m,"United States",t[m],"USD billions",t.url,t.release])));
 Object.keys(wbCodes).forEach(m=>wb[m].forEach(r=>rows.push(["World Bank WDI",r.year,m,[...countries,...regionMeta,["WLD","World"]].find(x=>x[0]===r.id)?.[1]||r.id,r.value,"USD billions","https://data.worldbank.org/indicator/"+wbCodes[m],"annual"])));
 fx.forEach(r=>rows.push(["FX official reference",r.date,"units per USD",r.quote,r.rate,"local currency units","https://frankfurter.dev/",r.date]));
 const csv=rows.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(",")).join("\r\n");
 const url=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8;"}));const a=document.createElement("a");a.href=url;a.download="beyond-illusions-market-data-"+new Date().toISOString().slice(0,10)+".csv";document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),3000);toast("Exported source snapshots and reference statistics (not embedded quotes).")
}
function renderSources(){
 const sources=[
 ["TradingView","Exchange feed","Interactive market pricing and economic calendar. Real-time or delayed quotes depend on instrument, exchange and provider entitlements. Some instruments may be unavailable in embedded widgets. CFDs are indicative proxies, not cash-index values. External widget availability is not controlled by this dashboard.","https://www.tradingview.com/widget-docs/"],
 ["U.S. Treasury · TIC","Monthly · initial-release snapshot","The source reports cross-border securities and banking flows. The May–October 2026 series is a dated static snapshot from the six monthly press releases. Review the official release calendar for new data and revisions.","https://home.treasury.gov/data/treasury-international-capital-tic-system/release-dates-of-tic-data"],
 ["World Bank · FDI","Annual · API + snapshot","Foreign direct investment net inflows, current U.S. dollars; series BX.KLT.DINV.CD.WD. Source data: IMF, UNCTAD, national sources. License CC BY 4.0. Refresh attempts the official API.","https://data.worldbank.org/indicator/BX.KLT.DINV.CD.WD"],
 ["World Bank · portfolio equity","Annual · API + partial snapshot","Balance-of-payments portfolio equity net inflows; series BX.PEF.TOTL.CD.WD. The API provides historical observations for selected economies. CC BY 4.0.","https://data.worldbank.org/indicator/BX.PEF.TOTL.CD.WD"],
 ["Frankfurter","Official daily reference rates","Reference FX rates compiled from central banks and other official sources. The dashboard requests data on load and every five minutes; the observation is the published reference date.","https://frankfurter.dev/"],
 ["Market close snapshot","Dec 17, 2026 · historical","Closing observations verified from AP (U.S. indices), Reuters (STOXX 600), and RTHK (Hang Seng and Shanghai). Fixed historical values, not live quote substitutes. Source links are included in the Markets table.","https://apnews.com/article/b2472dc7c7411c261a8b7c7834f58d33"]
 ];
 $("sourceCards").innerHTML=sources.map(([name,type,desc,url])=>`<article class="panel source-card"><span class="pill">${type}</span><h2>${name}</h2><p>${desc}</p><a href="${url}" target="_blank" rel="noopener">Open source</a></article>`).join("")
}
document.addEventListener("click",e=>{
 const target=e.target.closest("button");if(!target)return;
 if(target.dataset.view)showView(target.dataset.view);
 if(target.dataset.jump)showView(target.dataset.jump);
 if(target.dataset.asset)showView("markets",target.dataset.asset);
 if(target.dataset.symbol)showView("markets","Equities",target.dataset.symbol);
 if(target.dataset.chart)chooseChart(target.dataset.chart);
 if(target.dataset.sort){if(sortKey===target.dataset.sort)descending=!descending;else{sortKey=target.dataset.sort;descending=sortKey==="value"}renderFlowTable()}
});
$("mobileMenu").onclick=()=>$("sidebar").classList.toggle("open");
$("refresh").onclick=()=>refreshAll(true);
$("export").onclick=exportData;
$("overviewSymbol").onchange=()=>chart("overviewChart",$("overviewSymbol").value);
$("marketSymbol").onchange=()=>chooseChart($("marketSymbol").value);
$("ticType").onchange=()=>renderBars("ticDetail",$("ticType").value);
$("flowMetric").onchange=()=>renderFlowTable(true);
$("flowRegion").onchange=()=>renderFlowTable();
$("flowYear").onchange=()=>renderFlowTable();
for(const m of ["fdi","equity"]){const c=getCached("cg-wb-"+m);if(c?.data?.length){wb[m]=c.data;wbMode[m]="Cached World Bank data · retrieved "+new Date(c.time).toLocaleDateString("en-US")}}
const cachedFX=getCached("cg-fx");if(cachedFX?.data?.length){fx=cachedFX.data;renderFx("cached")}
renderSnapshot();renderSources();updateClocks();setInterval(updateClocks,1000);
renderBars("ticOverview");renderBars("ticDetail");renderBreakdown();renderRegions();renderFlowTable(true);
populateSelect($("overviewSymbol"),[assetGroups.Crypto[0],assetGroups.Commodities[0],assetGroups.Commodities[2],assetGroups.FX[1],assetGroups.Equities[0],assetGroups.Equities[1],assetGroups.Equities[2],assetGroups.Equities[3],assetGroups.Equities[6],assetGroups.Rates[1]],"COINBASE:BTCUSD");
initTicker();chart("overviewChart","COINBASE:BTCUSD");const initialView=location.hash.slice(1);if(["markets","flows","macro","sources"].includes(initialView))showView(initialView);refreshAll();
window.addEventListener("hashchange",()=>{const name=location.hash.slice(1);if(["overview","markets","flows","macro","sources"].includes(name))showView(name)});
setInterval(()=>renewFx().catch(()=>renderFx(fx.length?"cached":"")),300000);
setInterval(()=>{renewWorldBank("fdi").catch(()=>{});renewWorldBank("equity").catch(()=>{})},3600000);

})();
