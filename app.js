"use strict";
const CATEGORIES=["Home","World","Economics","Markets","Industries","Capital Flows","Geopolitics","Law & Policy","Analysis","Series","Podcast","About"];
const TOPIC_IMAGES={
  "World":"https://images.unsplash.com/photo-1494412519320-aa613dfb7738?auto=format&fit=crop&w=900&q=80",
  "Economics":"https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?auto=format&fit=crop&w=900&q=80",
  "Markets":"https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?auto=format&fit=crop&w=900&q=80",
  "Industries":"https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80",
  "Capital Flows":"https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=900&q=80",
  "Geopolitics":"https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?auto=format&fit=crop&w=900&q=80",
  "Law & Policy":"https://images.unsplash.com/photo-1589829545856-d10d557cf95f?auto=format&fit=crop&w=900&q=80"
};
const PREVIEWS=[
 {slug:"tariffs-trade-global-power",title:"Tariffs, Trade, and Global Power",category:"Geopolitics",description:"The economic forces, strategic interests and capital movements behind competition between the United States and China.",image:TOPIC_IMAGES.World,preview:true},
 {slug:"new-global-trade-map",title:"The New Global Trade Map",category:"World",description:"How supply chains, industrial policy and shifting investment patterns shape economic relationships.",image:TOPIC_IMAGES.World,preview:true},
 {slug:"private-capital-geopolitics",title:"Private Capital's Growing Role in Geopolitics",category:"Capital Flows",description:"Understanding private equity, sovereign wealth funds and the ownership of strategic industries.",image:TOPIC_IMAGES["Capital Flows"],preview:true},
 {slug:"energy-transition-capital",title:"The Energy Transition: Capital, Winners and Risk",category:"Industries",description:"Where investment is moving and how to distinguish forecasts from demonstrated results.",image:"https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?auto=format&fit=crop&w=900&q=80",preview:true},
 {slug:"semiconductor-power",title:"The Semiconductor Battle: Chips, Capital and National Security",category:"Industries",description:"What control over chip design, fabrication and investment may mean for the global economy.",image:TOPIC_IMAGES.Industries,preview:true},
 {slug:"sovereign-capital",title:"Where Global Capital Is Moving",category:"Markets",description:"A framework for tracing investments, financial incentives and political exposure.",image:TOPIC_IMAGES.Economics,preview:true},
 {slug:"europe-competitiveness",title:"Europe's Competitiveness Question",category:"Economics",description:"Which structural forces shape productivity, investment and economic growth?",image:"https://images.unsplash.com/photo-1485081669829-bacb8c7bb1f3?auto=format&fit=crop&w=900&q=80",preview:true},
 {slug:"sanctions-law-markets",title:"Sanctions, Markets and Global Capital",category:"Law & Policy",description:"How legal frameworks and cross-border restrictions shape investor and corporate decisions.",image:TOPIC_IMAGES["Law & Policy"],preview:true}
];
const $=s=>document.querySelector(s);
const esc=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const safeHref=(url)=>{try{const u=new URL(url,location.href);return ["http:","https:"].includes(u.protocol)?u.href:""}catch{return ""}};
const safeImage=(url)=>safeHref(url)||TOPIC_IMAGES.World;
const slugify=(s)=>String(s).toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"").slice(0,90);
const state={category:"Home",search:"",stories:PREVIEWS.slice(),config:{publicationName:"Beyond Illusions",substackUrl:"",youtubeUrl:"",spotifyUrl:""},liveCount:0};
function notice(message){const el=$("#notice");el.textContent=message;el.hidden=false;clearTimeout(notice.timer);notice.timer=setTimeout(()=>el.hidden=true,5500)}
function isConfigured(url){return Boolean(safeHref(url))&&/^https?:\/\//.test(url)}
function wireSubscription(){
  document.querySelectorAll(".subscribe-action").forEach(b=>b.onclick=()=>subscribe());
  $("#header-subscribe").onclick=(e)=>{e.preventDefault();subscribe()};
}
function subscribe(){
  const u=state.config.substackUrl;
  if(isConfigured(u)){window.open(safeHref(u.replace(/\/$/,"")+"/subscribe"),"_blank","noopener,noreferrer")}else notice("Substack is not connected yet. Add the publication URL in config/site.json.");
}
function setPodcastLinks(){
  for(const [id,key] of [["#youtube-link","youtubeUrl"],["#spotify-link","spotifyUrl"]]){
    const el=$(id),href=state.config[key];
    if(isConfigured(href)){el.href=safeHref(href);el.target="_blank";el.rel="noopener noreferrer"}
    else el.onclick=e=>{e.preventDefault();notice("The "+key.replace("Url","")+" channel URL has not been configured yet.")};
  }
}
function fromFeed(raw){
 const items=Array.isArray(raw)?raw:(Array.isArray(raw.items)?raw.items:[]);
 return items.filter(x=>x&&x.title&&isConfigured(x.link)).map((x,i)=>({
 slug:"substack-"+slugify(x.guid||x.link||x.title)+"-"+i,
 title:String(x.title),
 category:x.category&&CATEGORIES.includes(x.category)?x.category:"Analysis",
 description:String(x.description||x.excerpt||"Read the full article on Substack.").replace(/<[^>]+>/g," ").replace(/\s+/g," ").trim().slice(0,330),
 image:safeImage(x.image||x.enclosure||TOPIC_IMAGES["Capital Flows"]),
 date:x.pubDate||x.date||"",
 link:safeHref(x.link),
 page:typeof x.page==="string"&&/^articles\/[a-z0-9-]+\/$/.test(x.page)?x.page:"",
 tags:x.tags||{},series:x.series||"",seriesPart:x.seriesPart||0,
 preview:false
 }));
}
function storyButton(a,small=false){
 const cat=esc(a.category),date=a.preview?"EDITORIAL CONCEPT":(a.date?new Date(a.date).toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric"}):"PUBLISHED ON SUBSTACK");
 if(small)return '<button class="latest-item" data-slug="'+esc(a.slug)+'"><img loading="lazy" src="'+esc(safeImage(a.image))+'" alt=""><span><strong>'+esc(a.title)+'</strong><small>'+cat+' · '+esc(date)+'</small></span></button>';
 return '<button class="story-card" data-slug="'+esc(a.slug)+'"><div class="image-wrap"><img loading="lazy" src="'+esc(safeImage(a.image))+'" alt=""></div><span class="card-tag">'+cat+' <span aria-hidden="true">/</span> '+esc(date)+'</span><h3>'+esc(a.title)+'</h3><p>'+esc(a.description)+'</p><div class="card-meta">'+(a.preview?"EXPLORE THE ISSUE":"READ ARTICLE")+' →</div></button>';
}
function filtered(){
 const q=state.search.toLowerCase();
 return state.stories.filter(x=>(state.category==="Home"||state.category==="Analysis"||x.category===state.category)&&[x.title,x.description,x.category,x.series,...Object.values(x.tags||{}).flat()].join(" ").toLowerCase().includes(q));
}
function updateHero(story){
 if(!story)return;
 const hero=$("#hero-story");
 hero.querySelector("h1").textContent=story.title;
 hero.querySelector(".hero-content p").textContent=story.description;
 hero.querySelector(".eyebrow").textContent=story.preview?"FEATURED ANALYSIS · EDITORIAL PREVIEW":"FEATURED ANALYSIS · PUBLISHED ON SUBSTACK";
 hero.querySelector("[data-story]").dataset.story=story.slug;
 hero.querySelector("[data-story]").innerHTML=story.preview?"Explore the framework →":"Read the analysis →";
 hero.style.backgroundImage="url("+JSON.stringify(safeImage(story.image))+")";
}
function renderNav(){
 $("#nav-links").innerHTML=CATEGORIES.map(c=>'<button type="button" data-nav="'+esc(c)+'" class="'+(c===state.category?"active":"")+'">'+esc(c)+'</button>').join("");
}
function renderFilters(){
 const cats=["All","World","Economics","Markets","Industries","Capital Flows","Geopolitics","Law & Policy"];
 $("#filter-row").innerHTML=cats.map(c=>'<button type="button" data-filter="'+esc(c)+'" class="'+(state.category===(c==="All"?"Home":c)?"active":"")+'">'+esc(c)+'</button>').join("");
}
function render(){
 renderNav();renderFilters();
 const filter=$("#filter-row"); let panel=$("#tag-explorer"); if(!panel){panel=document.createElement("div");panel.id="tag-explorer";panel.className="filter-row";filter.after(panel)} const tags=[...new Set(state.stories.flatMap(x=>[x.series,...Object.values(x.tags||{}).flat()]).filter(Boolean))].sort(); panel.innerHTML='<label for="tag-select">Explore by tag </label><select id="tag-select"><option value="">All tags</option>'+tags.map(t=>'<option value="'+esc(t)+'">'+esc(t)+'</option>').join("")+'</select>'; panel.querySelector("select").value=state.search; panel.querySelector("select").onchange=e=>{state.category="Home";state.search=e.target.value;$("#search-input").value=state.search;render()};
 const matches=filtered(),home=state.category==="Home"&&!state.search;
 $("#featured-section").hidden=!home;
 $("#capital-feature").hidden=!home;
 $("#articles-title").textContent=state.search?"Search Results":state.category==="Home"?"Top Stories":state.category==="Analysis"?"All Analysis":state.category;
 const shown=(home?matches.filter(a=>a.slug!==$("#hero-story").querySelector("[data-story]").dataset.story):matches);
 $("#story-grid").innerHTML=shown.map(x=>storyButton(x)).join("");
 $("#empty-state").hidden=shown.length>0;
 const breaking=$("#breaking-analysis");
 if(breaking){const recent=state.stories.filter(x=>!x.preview&&Date.now()-Date.parse(x.date)<48*3600000&&Date.parse(x.date)<=Date.now());breaking.hidden=!recent.length;breaking.querySelector("div").innerHTML=recent.slice(0,3).map(x=>'<button class="text-link" data-slug="'+esc(x.slug)+'">'+esc(x.title)+' →</button>').join(" ");}
 $("#latest-list").innerHTML=(state.liveCount?state.stories.filter(x=>!x.preview):state.stories.slice(3)).slice(0,4).map(x=>storyButton(x,true)).join("");
 $("#all-articles").textContent=home?"View all analysis →":"Reset filters →";
}
function navigate(category){
 if(category==="Series"){location.href="series/every-accusation-is-an-admission/";return}
 if(category==="Podcast"){document.body.classList.remove("article-open");$("#article-view").hidden=true;document.querySelector("#podcast").scrollIntoView({behavior:"smooth"});return}
 if(category==="About"){document.body.classList.remove("article-open");$("#article-view").hidden=true;document.querySelector("#about").scrollIntoView({behavior:"smooth"});return}
 state.category=category;state.search="";$("#search-input").value="";
 closeArticle(false);render();$("#articles-section").scrollIntoView({behavior:"smooth",block:"start"});
 $(".site-nav").classList.remove("open");$("#mobile-menu").setAttribute("aria-expanded","false");
}
function showStory(slug,push=true){
 const a=state.stories.find(s=>s.slug===slug);if(!a)return;
 if(a.page){location.href=a.page;return}
 const date=a.date?new Date(a.date).toLocaleDateString("en-US",{year:"numeric",month:"long",day:"numeric"}):"";
 const framework=["The Issue / Question","Applicable Rules, Law or Economic Principles","Historical Context and Key Players","Analysis, Evidence and Competing Claims","Conclusion and Implications"];
 const content=a.preview?
  '<p class="editorial-note">Editorial concept only. This is a proposed article topic and analytical outline, not a reported or published article. No conclusions have been asserted.</p><h2>Questions for investigation</h2><p>'+esc(a.description)+'</p><h2>Beyond Illusions analysis framework</h2><ol>'+framework.map(t=>'<li>'+esc(t)+'</li>').join("")+'</ol><p>Supporting legal authorities, economic data, source documents and competing viewpoints will be included when the article is commissioned and researched.</p>':
  '<p>'+esc(a.description)+'</p><p>The full original article is published on Substack. Follow the link below for the complete text, references and subscription options.</p><a class="button button-dark external-action" target="_blank" rel="noopener noreferrer" href="'+esc(a.link)+'">Read the full article on Substack ↗</a>';
 $("#article-body").innerHTML='<div class="article-eyebrow">'+esc(a.category.toUpperCase())+' / '+(a.preview?"EDITORIAL PREVIEW":"PUBLISHED ANALYSIS")+'</div><h1>'+esc(a.title)+'</h1><p class="dek">'+esc(a.description)+'</p><div class="article-meta">BEYOND ILLUSIONS'+(date?' · '+esc(date.toUpperCase()):'')+'</div><img class="article-image" src="'+esc(safeImage(a.image))+'" alt="Editorial illustration">'+content;
 $("#article-view").hidden=false;document.body.classList.add("article-open");$("#article-view").scrollTop=0;
 if(push)history.pushState({story:slug},"","?story="+encodeURIComponent(slug));
}
function closeArticle(push=true){$("#article-view").hidden=true;document.body.classList.remove("article-open");if(push&&location.search)history.pushState({},"",location.pathname+location.hash)}
function currentRoute(){const slug=new URLSearchParams(location.search).get("story");if(slug)showStory(slug,false);else closeArticle(false)}
function initializeEvents(){
 $("#today").textContent=new Date().toLocaleDateString("en-US",{weekday:"long",month:"long",day:"numeric",year:"numeric"}).toUpperCase();
 $("#year").textContent=new Date().getFullYear();
 $("#search-toggle").onclick=()=>{$("#search-panel").hidden=false;$("#search-input").focus()};
 $("#search-close").onclick=()=>{$("#search-panel").hidden=true;state.search="";$("#search-input").value="";render()};
 $("#search-input").oninput=e=>{state.search=e.target.value.trim();state.category="Home";render();$("#articles-section").scrollIntoView({behavior:"smooth",block:"start"})};
 $("#mobile-menu").onclick=()=>{const el=$(".site-nav"),open=el.classList.toggle("open");$("#mobile-menu").setAttribute("aria-expanded",String(open))};
 $("#all-articles").onclick=()=>{state.category=state.category==="Home"?"Analysis":"Home";state.search="";$("#search-input").value="";render()};
 $("#nav-links").addEventListener("click",e=>{const b=e.target.closest("[data-nav]");if(b)navigate(b.dataset.nav)});
 $("#filter-row").addEventListener("click",e=>{const b=e.target.closest("[data-filter]");if(b)navigate(b.dataset.filter==="All"?"Home":b.dataset.filter)});
 document.addEventListener("click",e=>{
  const story=e.target.closest("[data-slug], [data-story]");if(story)showStory(story.dataset.slug||story.dataset.story);
  const category=e.target.closest("[data-category]");if(category)navigate(category.dataset.category);
 });
 $("#article-back").onclick=()=>closeArticle();
 window.addEventListener("popstate",currentRoute);
 document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!$("#article-view").hidden)closeArticle()});
 wireSubscription();
}
async function loadConfiguration(){
 try{const r=await fetch("config/site.json",{cache:"no-store"});if(r.ok)state.config={...state.config,...await r.json()}}catch(e){console.info("Using default site configuration")}
 wireSubscription();setPodcastLinks();
}
async function loadFeed(){
 try{const r=await fetch("data/substack.json",{cache:"no-store"});if(!r.ok)return;
  const imported=fromFeed(await r.json());
  if(imported.length){state.stories=imported;state.liveCount=imported.length;updateHero(imported[0]);render()}
 }catch(e){console.info("No imported Substack articles yet")}
}
initializeEvents();render();Promise.all([loadConfiguration(),loadFeed()]).then(currentRoute);