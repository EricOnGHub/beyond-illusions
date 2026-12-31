"use strict";
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const base=document.querySelector('meta[name="site-root"]')?.content||'./';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem('bi-'+k))??d}catch{return d}};
const put=(k,v)=>{try{localStorage.setItem('bi-'+k,JSON.stringify(v))}catch{}};
const date=d=>new Date(d).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
let saved=get('saved',[]), followed=get('followed',[]), data=[];
const path=a=>base+a.page;
function saveButtons(){ $$('[data-save]').forEach(b=>{const yes=saved.includes(b.dataset.save);b.setAttribute('aria-pressed',String(yes));b.textContent=yes?'Saved ✓':'Save article'}); }
function theme(){document.body.classList.toggle('dark-mode',get('dark',false));let t=$('#theme');if(t){t.textContent=get('dark',false)?'Light mode':'Dark mode';t.setAttribute('aria-pressed',String(get('dark',false)))}}
theme();saveButtons();
$('#theme')?.addEventListener('click',()=>{put('dark',!get('dark',false));theme()});
// Keep the full desktop navigation; enhance small screens with a keyboard-accessible disclosure.
const mobileViewport=window.matchMedia('(max-width:760px)');
function initMobileNavigation(){
  const nav=$('nav[aria-label="Sections"]'), original=nav?.querySelector('.wrap');
  if(!original)return ()=>{};
  const links=[...original.querySelectorAll('a')];
  if(!links.length)return ()=>{};
  const mobile=document.createElement('div');mobile.className='wrap mobile-nav';
  const quick=document.createElement('div');quick.className='mobile-quick';
  const menu=document.createElement('div');menu.className='mobile-sections';menu.id='mobile-sections';menu.hidden=true;
  const labels=['Home','Global South','Intelligence'];
  for(const label of labels){
    const link=links.find(a=>a.textContent.trim()===label);
    if(link)quick.append(link.cloneNode(true));
  }
  for(const link of links)if(!labels.includes(link.textContent.trim()))menu.append(link.cloneNode(true));
  const toggle=document.createElement('button');toggle.type='button';toggle.className='section-toggle';
  toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls',menu.id);toggle.textContent='Sections ▾';
  quick.append(toggle);mobile.append(quick,menu);nav.append(mobile);nav.classList.add('mobile-ready');
  const close=(focus=false)=>{menu.hidden=true;toggle.setAttribute('aria-expanded','false');toggle.textContent='Sections ▾';if(focus)toggle.focus()};
  toggle.addEventListener('click',()=>{
    if(!menu.hidden){close();return}
    const search=$('#site-search');if(search)search.hidden=true;
    $('#search-toggle')?.setAttribute('aria-expanded','false');
    menu.hidden=false;toggle.setAttribute('aria-expanded','true');toggle.textContent='Sections ▴';
  });
  nav.addEventListener('keydown',e=>{if(e.key==='Escape'&&!menu.hidden){e.preventDefault();close(true)}});
  document.addEventListener('click',e=>{if(!menu.hidden&&!nav.contains(e.target))close()});
  mobileViewport.addEventListener('change',()=>close());
  return close;
}
const closeSections=initMobileNavigation();
$('#search-toggle')?.addEventListener('click',()=>{
  const p=$('#site-search'),button=$('#search-toggle');if(!p)return;
  p.hidden=!p.hidden;button.setAttribute('aria-expanded',String(!p.hidden));
  if(!p.hidden){closeSections();p.querySelector('input')?.focus()}
});
$('#site-search')?.addEventListener('keydown',e=>{
  if(e.key==='Escape'){$('#site-search').hidden=true;$('#search-toggle')?.setAttribute('aria-expanded','false');$('#search-toggle')?.focus()}
});
document.addEventListener('click',e=>{let b=e.target.closest('[data-save]');if(b){let id=b.dataset.save;saved=saved.includes(id)?saved.filter(x=>x!==id):[...saved,id];put('saved',saved);saveButtons();if($('#saved-list'))renderSaved()}
 b=e.target.closest('[data-follow]');if(b){let id=b.dataset.follow;followed=followed.includes(id)?followed.filter(x=>x!==id):[...followed,id];put('followed',followed);followButtons();if($('#saved-list'))renderSaved()}
});
function followButtons(){$$('[data-follow]').forEach(b=>{let yes=followed.includes(b.dataset.follow);b.textContent=yes?'Following ✓':'Follow topic';b.setAttribute('aria-pressed',String(yes))})}followButtons();
const aTags=a=>Object.values(a.tags||{}).flat();
const searchable=a=>[a.title,a.description,a.category,a.series,...aTags(a),a.searchText].join(' ').toLowerCase();
const articleCard=a=>'<article class="story"><div><span class="kicker">'+esc(a.category)+'</span><h2><a href="'+esc(path(a))+'">'+esc(a.title)+'</a></h2><p>'+esc(a.description)+'</p><div class="meta">'+esc(date(a.date))+' · '+esc(a.readMinutes||'')+' min read</div></div><button class="save" data-save="'+esc(a.page)+'">Save article</button></article>';
function renderArchive(){let box=$('#archive-results');if(!box)return;const q=$('#q').value.toLowerCase().trim(),cat=$('#category').value,tag=$('#tag').value;let terms=q.split(/\s+/).filter(Boolean);const matches=data.filter(a=>(!cat||a.category===cat)&&(!tag||aTags(a).includes(tag))&&terms.every(t=>searchable(a).includes(t)));box.innerHTML=matches.map(articleCard).join('')||'<p>No matching articles. Try a different search or filter.</p>';$('#result-count').textContent=matches.length+' articles';saveButtons()}
function renderSaved(){let b=$('#saved-list');if(!b)return;b.innerHTML=data.filter(a=>saved.includes(a.page)).map(articleCard).join('')||'<p>No saved articles yet. Use Save article as you read.</p>';$('#followed-list').innerHTML=followed.length?'<p class="chips">'+followed.map(t=>'<a class="chip" href="'+esc(base+'archive/?tag='+encodeURIComponent(t))+'">'+esc(t)+'</a>').join('')+'</p>':'<p>No topics followed yet.</p>';$('#recent-results').innerHTML=get('recent',[]).map(id=>data.find(a=>a.page===id)).filter(Boolean).map(articleCard).join('')||'<p>No recently viewed articles yet.</p>';$('#personal-results').innerHTML=data.filter(a=>followed.some(t=>aTags(a).includes(t))).map(articleCard).join('')||'<p>Follow topics in Intelligence to personalize this list.</p>';saveButtons()}
function research(){let input=$('#research-query'),out=$('#research-results');if(!input||!out)return;const words=input.value.toLowerCase().match(/[\p{L}\p{N}]+/gu)||[],stop=new Set('what how why where does did is are the of in to a an and or for from about explain me please with'.split(' '));const terms=[...new Set(words.filter(w=>w.length>2&&!stop.has(w)))];if(!terms.length){out.textContent='Enter a specific topic or question.';return}const ranked=data.map(a=>{const title=[a.title,a.category,...aTags(a)].join(' ').toLowerCase();let score=terms.reduce((n,t)=>n+(title.includes(t)?5:0)+(searchable(a).includes(t)?1:0),0);return {a,score}}).filter(x=>x.score).sort((a,b)=>b.score-a.score).slice(0,5);out.innerHTML=ranked.length?ranked.map(({a})=>{const passages=(a.passages||[]).map(p=>({p,s:terms.filter(t=>p.toLowerCase().includes(t)).length})).sort((x,y)=>y.s-x.s);let p=passages[0]?.s?passages[0].p:a.description;return '<div class="answer-result"><a href="'+esc(path(a))+'">'+esc(a.title)+'</a><p>'+esc(p)+'</p><small>'+esc(date(a.date))+' · Article excerpt</small></div>'}).join(''):'<p>No archive match. Try a shorter or different question.</p>'}
async function init(){try{const r=await fetch(base+'data/research.json');if(!r.ok)throw Error();const files=await r.json();data=await Promise.all(files.map(async f=>{const response=await fetch(base+f);if(!response.ok)throw Error();return response.json()}));if($('#archive-results')){const params=new URLSearchParams(location.search);$('#q').value=params.get('q')||'';$('#category').value=params.get('category')||'';$('#tag').innerHTML='<option value="">All editorial tags</option>'+[...new Set(data.flatMap(aTags))].sort().map(t=>'<option>'+esc(t)+'</option>').join('');$('#tag').value=params.get('tag')||'';$$('.filters input,.filters select').forEach(e=>e.addEventListener('input',renderArchive));renderArchive()}renderSaved();$('#research-form')?.addEventListener('submit',e=>{e.preventDefault();research()});}catch{let e=$('#archive-results')||$('#saved-list')||$('#research-results');if(e)e.textContent='The search index could not be loaded. Please refresh or use the homepage links.'}}
if($('#archive-results')||$('#saved-list')||$('#research-form'))init();
// Portable MP3 is the primary narration path. Browser speech is an explicit fallback.
function initArticleAudio(article) {
  const button = $('#listen');
  if (!button) return;
  const slug = (article.dataset.page || '').match(/^articles\/([a-z0-9-]+)\/$/)?.[1];
  if (!slug) { button.hidden = true; return; }
  const url = base + 'audio/' + slug + '.mp3';
  let panel = $('#article-audio');
  // Also support pages cached before the player markup was introduced.
  if (!panel) {
    panel = document.createElement('section');
    panel.id = 'article-audio';
    panel.className = 'audio-panel';
    panel.hidden = true;
    panel.innerHTML = '<audio id="narration" controls preload="none" playsinline aria-label="Article narration"></audio><div class="audio-actions"><a id="audio-download" download>Download MP3</a><button id="voice-fallback" class="btn" type="button">Use device voice</button></div><p id="audio-status" class="status" role="status" aria-live="polite"></p>';
    button.closest('.article-tools').after(panel);
  }
  const media = $('#narration'), status = $('#audio-status'), fallback = $('#voice-fallback');
  const download = $('#audio-download');
  if (!media || !status || !fallback || !download) return;
  media.src = url;
  download.href = url;
  button.setAttribute('aria-controls', panel.id);
  button.setAttribute('aria-expanded', 'false');
  const speech = window.speechSynthesis;
  let run = 0, voiceActive = false, utterance = null, watchdog = null, mediaRequested = false;
  const stopTimer = () => { clearTimeout(watchdog); watchdog = null; };
  const show = () => { panel.hidden = false; button.setAttribute('aria-expanded', 'true'); };
  const say = value => { status.textContent = value; };
  const cancelVoice = () => {
    run++; voiceActive = false; stopTimer(); utterance = null;
    if (speech) speech.cancel();
    fallback.textContent = 'Use device voice';
  };
  const voiceFailure = token => {
    if (token !== run) return;
    cancelVoice();
    button.textContent = 'Listen';
    say('Your device voice could not start. Try the MP3 player or open this page in Chrome or Safari.');
  };
  function splitSpeech(text, max = 180) {
    const words = text.replace(/\s+/g, ' ').trim().split(' ');
    const chunks = [];
    let next = '';
    for (let word of words) {
      if (next && next.length + word.length + 1 > max) { chunks.push(next); next = ''; }
      next += (next ? ' ' : '') + word;
      if (next.length > 85 && /[.!?]$/.test(word)) { chunks.push(next); next = ''; }
    }
    if (next) chunks.push(next);
    return chunks;
  }
  fallback.hidden = !speech || typeof window.SpeechSynthesisUtterance !== 'function';
  if (!fallback.hidden) { try { speech.getVoices(); } catch {} }
  fallback.addEventListener('click', () => {
    show();
    if (voiceActive) {
      cancelVoice(); button.textContent = 'Listen'; say('Device narration stopped.'); return;
    }
    media.pause();
    cancelVoice();
    const chunks = splitSpeech(($('.article-shell h1')?.innerText || '') + '. ' + article.innerText);
    if (!chunks.length || !speech) { say('No narration available on this device.'); return; }
    const token = ++run;
    voiceActive = true;
    fallback.textContent = 'Stop device voice';
    button.textContent = 'Stop audio';
    say('Starting device narration…');
    const speakNext = index => {
      if (token !== run || !voiceActive) return;
      if (index === chunks.length) {
        cancelVoice(); button.textContent = 'Listen'; say('Narration finished.'); return;
      }
      utterance = new window.SpeechSynthesisUtterance(chunks[index]);
      utterance.lang = 'en-US';
      const voices = speech.getVoices();
      const selected = voices.find(v => v.lang === 'en-US' && v.default) || voices.find(v => v.lang === 'en-US') || voices.find(v => /^en[-_]/i.test(v.lang));
      if (selected) utterance.voice = selected;
      utterance.onstart = () => { if (token === run) { stopTimer(); say('Playing device narration…'); } };
      utterance.onend = () => { if (token === run) { stopTimer(); speakNext(index + 1); } };
      utterance.onerror = () => voiceFailure(token);
      stopTimer();
      watchdog = setTimeout(() => voiceFailure(token), 12000);
      try { speech.speak(utterance); } catch { voiceFailure(token); }
    };
    try { if (speech.paused) speech.resume(); speakNext(0); } catch { voiceFailure(token); }
  });
  function startMedia() {
    show();
    if (voiceActive) cancelVoice();
    mediaRequested = true;
    button.textContent = 'Loading audio…';
    say('Loading English narration…');
    // Call play synchronously in the click handler to satisfy mobile autoplay rules.
    try {
      if (media.error) media.load();
      const playing = media.play();
      if (playing && typeof playing.catch === 'function') playing.catch(() => {
        if (!mediaRequested || voiceActive) return;
        button.textContent = 'Listen';
        say('Playback did not start. Tap the play control below, open the MP3, or try your device voice.');
      });
    } catch {
      button.textContent = 'Listen';
      say('This browser could not start playback. Try opening the MP3 or using your device voice.');
    }
  }
  button.addEventListener('click', () => {
    show();
    if (voiceActive) {
      cancelVoice(); button.textContent = 'Listen'; say('Narration stopped.'); return;
    }
    if (!media.paused && !media.ended) { media.pause(); return; }
    startMedia();
  });
  media.addEventListener('play', () => { show(); mediaRequested = true; if (voiceActive) cancelVoice(); });
  media.addEventListener('playing', () => { button.textContent = 'Pause audio'; say('Playing English narration.'); });
  media.addEventListener('waiting', () => { if (!voiceActive && mediaRequested) say('Buffering audio…'); });
  media.addEventListener('pause', () => { if (!voiceActive && !media.ended) { button.textContent = 'Resume audio'; say('Narration paused.'); } });
  media.addEventListener('ended', () => { mediaRequested = false; button.textContent = 'Listen'; say('Narration finished.'); });
  media.addEventListener('error', () => {
    if (!mediaRequested || voiceActive) return;
    button.textContent = 'Listen';
    say('The audio file could not load. Check your internet connection, open the MP3, or try your device voice.');
  });
  window.addEventListener('pagehide', () => { media.pause(); cancelVoice(); });
}

const article=$('.article-text');if(article){const id=article.dataset.page;let rec=get('recent',[]).filter(x=>x!==id);put('recent',[id,...rec].slice(0,15));const setSize=n=>{document.documentElement.style.setProperty('--scale',n);put('scale',n)};if($('#size-up')&&$('#size-down'))setSize(get('scale',1));$('#size-up')?.addEventListener('click',()=>setSize(Math.min(1.6,get('scale',1)+.1)));$('#size-down')?.addEventListener('click',()=>setSize(Math.max(.85,get('scale',1)-.1)));$('#print')?.addEventListener('click',()=>print());$('#share')?.addEventListener('click',async()=>{try{if(navigator.share)await navigator.share({title:document.title,url:location.href});else{await navigator.clipboard.writeText(location.href);$('#share').textContent='Link copied'}}catch{}});initArticleAudio(article);const contents=$('.toc details');
if(contents){
  const adjustContents=()=>{contents.open=!mobileViewport.matches};
  adjustContents();mobileViewport.addEventListener('change',adjustContents);
  contents.addEventListener('click',e=>{if(mobileViewport.matches&&e.target.closest('a[href^="#"]'))contents.open=false});
}
const bar=$('#progress');
function progress(){if(!bar)return;const rect=article.getBoundingClientRect(),readingTop=70;const distance=Math.max(1,rect.height-window.innerHeight+readingTop);bar.style.width=Math.min(100,Math.max(0,100*(readingTop-rect.top)/distance))+'%'}
window.addEventListener('scroll',progress,{passive:true});window.addEventListener('resize',progress);if('ResizeObserver'in window)new ResizeObserver(progress).observe(article);progress()}
async function indicators(){if(!$('#indicator-grid'))return;const codes=[['NY.GDP.MKTP.CD','World GDP','USD',v=>'$'+(v/1e12).toFixed(1)+'T'],['FP.CPI.TOTL.ZG','Global inflation','annual %',v=>v.toFixed(1)+'%'],['NE.TRD.GNFS.ZS','Global trade','% of GDP',v=>v.toFixed(1)+'%']];await Promise.all(codes.map(async ([code,label,unit,fmt])=>{let el=document.querySelector('[data-indicator="'+code+'"]');try{let r=await fetch('https://api.worldbank.org/v2/country/WLD/indicator/'+code+'?format=json&per_page=15',{signal:AbortSignal.timeout(9000)});let j=await r.json();let row=j[1].find(x=>x.value!==null);if(!row)throw Error();el.querySelector('strong').textContent=fmt(row.value);el.querySelector('.status').textContent='World Bank · '+row.date+' · '+unit}catch{el.querySelector('.status').textContent='Data unavailable; open source below'}}))}
indicators();

const breaking=$('#breaking-analysis');if(breaking){let age=Date.now()-Date.parse(breaking.dataset.date);breaking.hidden=!(age>=0&&age<48*3600000)}
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register(base+'sw.js').catch(()=>{});
