"""Generate app/index.html -- the modified STILL demo (single file, offline).

STILL (stillu.netlify.app) is the user's music-wheel site. This modified
version keeps its identity -- Hindi / Punjabi / Haryanvi discovery wheel,
My List, private uploads -- and adds the Music Streaming Trends Analysis
dashboard (slicers, KPIs, top artists, genre/yearly trends, correlations)
driven by the cleaned dataset. Deploy the app/ folder to Netlify as-is.
"""
import json

import pandas as pd

df = pd.read_csv("data/spotify_tracks_clean.csv")
summary = json.load(open("data/summary.json"))
records = []
for i, r in df.iterrows():
    records.append({
        "id": r["track_id"], "t": r["track_name"], "a": r["artist"],
        "g": r["genre"], "y": None if pd.isna(r["release_year"]) else int(r["release_year"]),
        "s": int(r["streams"]), "p": float(r["popularity"]),
        "d": float(r["danceability"]), "e": float(r["energy"]),
        "v": float(r["valence"]), "ac": float(r["acousticness"]),
        "te": float(r["tempo"]), "du": int(r["duration_ms"]),
    })

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>STILL — Music Wheel + Streaming Trends Analysis</title>
<meta name="description" content="STILL is a free online music player. Spin the wheel to discover Hindi, Punjabi and Haryanvi songs, and explore music streaming trends: top artists, genres, yearly audio-feature trends and popularity correlations.">
<style>
:root{--bg:#0a0a0a;--card:#181818;--card2:#212121;--green:#1db954;--green2:#1ed760;--text:#fff;--muted:#b3b3b3;--line:#2a2a2a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:var(--green2)}header{position:sticky;top:0;z-index:20;background:rgba(10,10,10,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.nav{max-width:1180px;margin:auto;display:flex;align-items:center;gap:18px;padding:14px 20px;flex-wrap:wrap}
.logo{font-size:28px;font-weight:900;letter-spacing:3px}.logo span{color:var(--green)}
.badge{background:#12351f;color:#7ee2a3;border:1px solid #1f5c35;padding:4px 10px;border-radius:999px;font-size:12px}
.tabs{margin-left:auto;display:flex;gap:8px;flex-wrap:wrap}
.tab{background:var(--card2);color:var(--text);border:1px solid var(--line);padding:9px 16px;border-radius:999px;cursor:pointer;font-weight:600}
.tab.active{background:var(--green);color:#04150a;border-color:var(--green)}
main{max-width:1180px;margin:auto;padding:26px 20px 110px}
.hero{display:grid;grid-template-columns:1.1fr .9fr;gap:34px;align-items:center}
@media(max-width:860px){.hero{grid-template-columns:1fr}}
h1{font-size:clamp(34px,5.4vw,58px);line-height:1.05;margin:8px 0 14px}
h1 em{color:var(--green);font-style:normal}.sub{color:var(--muted);font-size:17px;line-height:1.6}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}
.chip{border:1px solid var(--line);background:var(--card);color:var(--muted);padding:6px 12px;border-radius:999px;font-size:13px;cursor:pointer}
.chip:hover{color:#fff;border-color:var(--green)}
.btn{background:var(--green);color:#04150a;border:0;padding:14px 28px;border-radius:999px;font-size:16px;font-weight:800;cursor:pointer}
.btn:hover{background:var(--green2)}.btn.ghost{background:transparent;color:#fff;border:1px solid #444}
.wheelwrap{display:flex;flex-direction:column;align-items:center;gap:16px}
.pointer{width:0;height:0;border-left:14px solid transparent;border-right:14px solid transparent;border-top:22px solid var(--green);margin-bottom:-8px;z-index:2}
.wheel{width:min(380px,86vw);aspect-ratio:1;border-radius:50%;position:relative;border:8px solid #222;
 background:conic-gradient(#1db954 0 30deg,#f59e0b 30deg 60deg,#ec4899 60deg 90deg,#3b82f6 90deg 120deg,#a855f7 120deg 150deg,#14b8a6 150deg 180deg,#ef4444 180deg 210deg,#84cc16 210deg 240deg,#f97316 240deg 270deg,#06b6d4 270deg 300deg,#eab308 300deg 330deg,#8b5cf6 330deg 360deg);
 transition:transform 4.2s cubic-bezier(.12,.8,.08,1);box-shadow:0 24px 70px rgba(0,0,0,.65)}
.wheel .hub{position:absolute;inset:38%;background:#111;border:4px solid #fff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:900;letter-spacing:2px}
.wlabel{position:absolute;left:50%;top:50%;font-size:12px;font-weight:800;color:#08130b;text-shadow:0 1px 0 rgba(255,255,255,.35);transform-origin:0 0;white-space:nowrap}
.result{font-size:20px;font-weight:800;min-height:28px}.result span{color:var(--green2)}
section{display:none}section.active{display:block}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:18px 0}
.kpi,.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px}
.kpi .n{font-size:30px;font-weight:900;color:var(--green2)}.kpi .l{color:var(--muted);font-size:13px;margin-top:4px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:16px;margin:16px 0}
.card h3{margin:0 0 14px;font-size:17px}.bar-row{display:grid;grid-template-columns:118px 1fr 64px;gap:10px;align-items:center;margin:8px 0;font-size:13px}
.bar{height:14px;background:#2a2a2a;border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--green),var(--green2));border-radius:99px}
.bar.neg i{background:linear-gradient(90deg,#ef4444,#f97316)}
.slicers{display:flex;flex-wrap:wrap;gap:14px;align-items:end;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px}
.slicers label{display:flex;flex-direction:column;gap:6px;color:var(--muted);font-size:13px;font-weight:600}
select,input[type=search]{background:#0f0f0f;color:#fff;border:1px solid #3a3a3a;border-radius:10px;padding:10px 12px;font-size:14px}
input[type=range]{accent-color:var(--green)}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.6px}
.heart{background:none;border:0;color:#666;font-size:19px;cursor:pointer}.heart.on{color:var(--green2)}
.track{display:flex;justify-content:space-between;gap:12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:13px 16px;margin:9px 0}
.track small{color:var(--muted);display:block;margin-top:2px}
.note{color:var(--muted);font-size:13px;line-height:1.6}
footer{border-top:1px solid var(--line);color:var(--muted);padding:26px 20px;text-align:center;font-size:13px}
.player{position:fixed;left:0;right:0;bottom:0;background:#111;border-top:1px solid var(--line);padding:10px 20px;display:flex;gap:16px;align-items:center;z-index:30}
.player audio{flex:1;min-width:160px}.player b{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:34vw}
h2{font-size:30px;margin:6px 0 8px}
</style></head><body>
<header><div class="nav">
  <div class="logo">STILL<span>.</span></div>
  <span class="badge">Modified demo · Music Streaming Trends Analysis</span>
  <nav class="tabs">
    <button class="tab active" data-tab="discover">Discover Wheel</button>
    <button class="tab" data-tab="trends">Trends Dashboard</button>
    <button class="tab" data-tab="mylist">My List (<span id="myCount">0</span>)</button>
  </nav>
</div></header>
<main>
<!-- DISCOVER -->
<section id="discover" class="active">
  <div class="hero">
    <div>
      <div class="badge">Hindi · Punjabi · Haryanvi · Bhojpuri · Retro · Lo-fi · Devotional</div>
      <h1>Spin the wheel.<br>Find your <em>next song.</em></h1>
      <p class="sub">STILL is a free online music player. Spin the wheel to discover Hindi and Bollywood songs, Punjabi hits, Haryanvi, Bhojpuri, Rajasthani, retro classics, ghazals, Sufi, bhajans, lo-fi, party, romantic, sad and workout music — now with a live streaming-trends dashboard built from the project dataset.</p>
      <div class="chips" id="catChips"></div>
      <button class="btn" id="spinBtn">🎡 Spin the Wheel</button>
      <button class="btn ghost" onclick="showTab('trends')">View Trends Dashboard →</button>
      <p class="note" style="margin-top:16px">Upload your own songs to a private library on this device:
        <label class="chip" style="display:inline-block">＋ Add my songs <input id="upload" type="file" accept="audio/*" multiple hidden></label>
      </p>
      <div id="uploads"></div>
    </div>
    <div class="wheelwrap">
      <div class="pointer"></div>
      <div class="wheel" id="wheel"><div class="hub">STILL</div></div>
      <div class="result" id="spinResult">Your pick will appear here</div>
    </div>
  </div>
  <h2 id="pickTitle" style="margin-top:36px">Recommended for you</h2>
  <p class="note" id="pickWhy">Top tracks from the analysis dataset by streams. Spin the wheel and this list re-ranks by audio features.</p>
  <div id="pickList"></div>
</section>

<!-- TRENDS -->
<section id="trends">
  <h2>Music Streaming Trends Dashboard</h2>
  <p class="note">Python audio-feature analysis + SQL top-artist queries, visualised. Use the slicers — every KPI and chart below recomputes live, like the Power BI version. <span id="qualityNote"></span></p>
  <div class="slicers">
    <label>Genre slicer<select id="fGenre"><option value="">All genres</option></select></label>
    <label>Year from<select id="fFrom"></select></label>
    <label>Year to<select id="fTo"></select></label>
    <label>Min popularity: <span id="popVal">0</span><input id="fPop" type="range" min="0" max="95" value="0"></label>
    <label>Search artist / track<input id="fSearch" type="search" placeholder="e.g. Drake"></label>
    <button class="btn ghost" id="resetBtn">Reset</button>
    <button class="btn" id="csvBtn">Download filtered CSV</button>
  </div>
  <div class="grid" id="kpis"></div>
  <div class="cards">
    <div class="card"><h3>🏆 Top 10 Artists by Streams</h3><div id="topArtists"></div></div>
    <div class="card"><h3>🎸 Total Streams by Genre</h3><div id="genreChart"></div></div>
    <div class="card"><h3>📈 Yearly Trend — Avg Popularity</h3><div id="yearChart"></div><p class="note" id="yearNote"></p></div>
    <div class="card"><h3>🔗 Correlation with Popularity (Pearson r)</h3><div id="corrChart"></div>
      <p class="note">Positive = feature rises with popularity. Danceability helps most; acousticness pulls the other way.</p></div>
  </div>
  <div class="card"><h3>🎵 Top Tracks (filtered)</h3>
    <div style="overflow-x:auto"><table><thead><tr><th>#</th><th>Track</th><th>Artist</th><th>Genre</th><th>Year</th><th>Streams</th><th>Popularity</th><th></th></tr></thead>
    <tbody id="trackTable"></tbody></table></div>
  </div>
</section>

<!-- MY LIST -->
<section id="mylist">
  <h2>My List</h2>
  <p class="note">Your favourite tracks, saved on this device. Tap ♥ on any track to add or remove it.</p>
  <div id="myList"></div>
</section>
</main>
<footer>STILL · stillu.netlify.app — modified demo for the Music Streaming Trends Analysis project (Python · Oracle SQL · Power BI).<br>
Demo dataset in the Spotify tracks schema; replace <code>data/sample_spotify_tracks_raw.csv</code> with the full Kaggle CSV and re-run the pipeline to refresh every number.</footer>
<div class="player"><b id="nowPlaying">♪ STILL player — upload a song to play it here</b><audio id="audio" controls></audio></div>

<script>
const DATA = __DATA__;
const QUALITY = __QUALITY__;
const $ = id => document.getElementById(id);
const fmt = n => n>=1e9 ? (n/1e9).toFixed(2)+"B" : n>=1e6 ? (n/1e6).toFixed(1)+"M" : n>=1e3 ? (n/1e3).toFixed(1)+"K" : ""+Math.round(n);
let myList = JSON.parse(localStorage.getItem("still_my_list")||"[]");

function showTab(name){
  document.querySelectorAll("section").forEach(s=>s.classList.toggle("active",s.id===name));
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active",t.dataset.tab===name));
  if(name==="mylist") renderMyList();
  window.scrollTo({top:0,behavior:"smooth"});
}
document.querySelectorAll(".tab").forEach(t=>t.onclick=()=>showTab(t.dataset.tab));

/* ---------- Wheel ---------- */
const CATS = [
 {name:"Hindi",       why:"Indian-genre tracks, ranked by streams", score:t=>t.g==="indian"?t.s:0},
 {name:"Punjabi",     why:"Indian tracks with high danceability", score:t=>t.g==="indian"?t.s*t.d:0},
 {name:"Haryanvi",    why:"Indian tracks with high energy", score:t=>t.g==="indian"?t.s*t.e:0},
 {name:"Bhojpuri",    why:"Indian tracks built for dancing", score:t=>t.g==="indian"?t.s*t.d*t.e:0},
 {name:"Retro",       why:"Classics from 2018 and earlier", score:t=>(t.y&&t.y<=2018)?t.s:0},
 {name:"Ghazal/Sufi", why:"Acoustic, slow-tempo tracks", score:t=>t.s*t.ac*(150-t.te)/100},
 {name:"Bhajan",      why:"Acoustic, positive, calm tracks", score:t=>t.s*t.ac*t.v},
 {name:"Lo-fi",       why:"Low energy, high acousticness", score:t=>t.s*(1-t.e)*t.ac},
 {name:"Party",       why:"High danceability + high energy", score:t=>t.s*t.d*t.e},
 {name:"Romantic",    why:"Warm valence with an acoustic feel", score:t=>t.s*t.v*t.ac},
 {name:"Sad",         why:"Low valence (musical positiveness)", score:t=>t.s*(1-t.v)},
 {name:"Workout",     why:"High energy and fast tempo", score:t=>t.s*t.e*t.te/100},
];
const wheel=$("wheel");
CATS.forEach((c,i)=>{
  const el=document.createElement("div"); el.className="wlabel"; el.textContent=c.name;
  const ang=(i*30+15)*Math.PI/180, r=Math.min(380,innerWidth*.86)/2-58;
  el.style.transform=`translate(${Math.cos(ang-Math.PI/2)*r}px,${Math.sin(ang-Math.PI/2)*r}px) translate(-50%,-50%) rotate(${i*30+15}deg)`;
  wheel.appendChild(el);
});
$("catChips").innerHTML = CATS.map((c,i)=>`<button class="chip" onclick="pickCategory(${i})">${c.name}</button>`).join("")
  + ["Rajasthani","Bollywood","Devotional"].map(n=>`<button class="chip" onclick="pickCategory(0)">${n}</button>`).join("");
let rotation=0, spinning=false;
$("spinBtn").onclick=()=>{
  if(spinning) return; spinning=true;
  const idx=Math.floor(Math.random()*CATS.length);
  rotation += 360*6 + ((360-(idx*30+15)) - (rotation%360) + 360)%360;
  wheel.style.transform=`rotate(${rotation}deg)`;
  $("spinResult").textContent="Spinning…";
  setTimeout(()=>{ spinning=false; pickCategory(idx,true); },4300);
};
function pickCategory(idx,fromSpin){
  const c=CATS[idx];
  $("spinResult").innerHTML=(fromSpin?"🎉 You landed on ":"Showing ")+`<span>${c.name}</span>`;
  $("pickTitle").textContent=c.name+" picks for you";
  $("pickWhy").textContent=c.why+" — re-ranked live from the dataset using audio features.";
  const picks=[...DATA].map(t=>({t,sc:c.score(t)})).filter(x=>x.sc>0)
    .sort((a,b)=>b.sc-a.sc).slice(0,8).map(x=>x.t);
  renderTracks($("pickList"),picks);
}
function heartBtn(t){return `<button class="heart ${myList.includes(t.id)?"on":""}" onclick="toggleFav('${t.id}')" title="Save to My List">♥</button>`;}
function renderTracks(el,tracks){
  el.innerHTML = tracks.length ? tracks.map(t=>`<div class="track"><div><b>${t.t}</b>
    <small>${t.a} · ${t.g} · ${t.y||"year n/a"} · ${fmt(t.s)} streams · popularity ${Math.round(t.p)}</small></div>
    ${heartBtn(t)}</div>`).join("") : `<p class="note">No tracks match yet — spin again.</p>`;
}
function toggleFav(id){
  myList = myList.includes(id) ? myList.filter(x=>x!==id) : [...myList,id];
  localStorage.setItem("still_my_list",JSON.stringify(myList));
  $("myCount").textContent=myList.length;
  document.querySelectorAll(".heart").forEach(h=>{});
  renderMyList(); refreshHearts();
}
function refreshHearts(){ /* re-render visible lists cheaply */
  const active=document.querySelector("section.active").id;
  if(active==="trends") renderDashboard();
}
function renderMyList(){
  $("myCount").textContent=myList.length;
  renderTracks($("myList"), DATA.filter(t=>myList.includes(t.id)));
  if(!myList.length) $("myList").innerHTML=`<p class="note">Nothing saved yet. Spin the wheel and tap ♥ on a track you like.</p>`;
}

/* ---------- Uploads (private, this device only) ---------- */
$("upload").onchange=e=>{
  [...e.target.files].forEach(f=>{
    const url=URL.createObjectURL(f);
    const div=document.createElement("div"); div.className="track";
    div.innerHTML=`<div><b>${f.name}</b><small>Private library · this device only</small></div>
      <button class="btn" style="padding:9px 18px">▶ Play</button>`;
    div.querySelector("button").onclick=()=>{
      $("audio").src=url; $("audio").play();
      $("nowPlaying").textContent="♪ "+f.name;
    };
    $("uploads").appendChild(div);
  });
};

/* ---------- Trends dashboard ---------- */
const genres=[...new Set(DATA.map(t=>t.g))].sort();
const years=DATA.map(t=>t.y).filter(Boolean);
const yMin=Math.min(...years), yMax=Math.max(...years);
$("fGenre").innerHTML+=genres.map(g=>`<option>${g}</option>`).join("");
for(let y=yMin;y<=yMax;y++){ $("fFrom").innerHTML+=`<option ${y===yMin?"selected":""}>${y}</option>`;
                             $("fTo").innerHTML+=`<option ${y===yMax?"selected":""}>${y}</option>`; }
$("qualityNote").textContent=`Data quality: ${QUALITY.duplicate_rows} duplicates removed, ${QUALITY.missing_release_date} missing release dates excluded from yearly trends, ${QUALITY.invalid_popularity} invalid popularity values fixed.`;
["fGenre","fFrom","fTo","fPop","fSearch"].forEach(id=>$(id).addEventListener("input",renderDashboard));
$("resetBtn").onclick=()=>{ $("fGenre").value=""; $("fFrom").value=yMin; $("fTo").value=yMax;
  $("fPop").value=0; $("fSearch").value=""; renderDashboard(); };
$("csvBtn").onclick=()=>{
  const rows=filtered();
  const csv="track,artist,genre,year,streams,popularity\n"+rows.map(t=>
    `"${t.t}","${t.a}",${t.g},${t.y||""},${t.s},${Math.round(t.p)}`).join("\n");
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));
  a.download="still_filtered_tracks.csv"; a.click();
};
function filtered(){
  const g=$("fGenre").value, from=+$("fFrom").value, to=+$("fTo").value,
        pop=+$("fPop").value, q=$("fSearch").value.toLowerCase();
  $("popVal").textContent=pop;
  return DATA.filter(t=>(!g||t.g===g)&&(!t.y||(t.y>=from&&t.y<=to))&&t.p>=pop
    &&(!q||t.a.toLowerCase().includes(q)||t.t.toLowerCase().includes(q)));
}
function bars(el,rows,max,format,neg){
  el.innerHTML=rows.map(r=>`<div class="bar-row"><span>${r[0]}</span>
    <div class="bar ${neg&&r[1]<0?"neg":""}"><i style="width:${max?Math.abs(r[1])/max*100:0}%"></i></div>
    <span>${format(r[1])}</span></div>`).join("")||`<p class="note">No data for these slicers.</p>`;
}
function pearson(rows,key){
  const n=rows.length; if(n<3) return 0;
  const mx=rows.reduce((s,t)=>s+t[key],0)/n, my=rows.reduce((s,t)=>s+t.p,0)/n;
  let num=0,dx=0,dy=0;
  rows.forEach(t=>{num+=(t[key]-mx)*(t.p-my);dx+=(t[key]-mx)**2;dy+=(t.p-my)**2;});
  return dx&&dy?num/Math.sqrt(dx*dy):0;
}
function renderDashboard(){
  const rows=filtered();
  const totalStreams=rows.reduce((s,t)=>s+t.s,0);
  const kpis=[[rows.length.toLocaleString(),"Tracks (filtered)"],
    [new Set(rows.map(t=>t.a)).size,"Artists"],
    [fmt(totalStreams),"Total streams"],
    [rows.length?(rows.reduce((s,t)=>s+t.p,0)/rows.length).toFixed(1):"—","Avg popularity / 100"],
    [rows.length?(rows.reduce((s,t)=>s+t.du,0)/rows.length/60000).toFixed(2)+" min":"—","Avg track duration"]];
  $("kpis").innerHTML=kpis.map(k=>`<div class="kpi"><div class="n">${k[0]}</div><div class="l">${k[1]}</div></div>`).join("");
  const byArtist={}, byGenre={}, byYear={};
  rows.forEach(t=>{ byArtist[t.a]=(byArtist[t.a]||0)+t.s;
                    byGenre[t.g]=(byGenre[t.g]||0)+t.s;
                    if(t.y){(byYear[t.y]=byYear[t.y]||[]).push(t.p);} });
  const topA=Object.entries(byArtist).sort((a,b)=>b[1]-a[1]).slice(0,10);
  bars($("topArtists"),topA,topA.length?topA[0][1]:0,v=>fmt(v));
  const gs=Object.entries(byGenre).sort((a,b)=>b[1]-a[1]);
  bars($("genreChart"),gs,gs.length?gs[0][1]:0,v=>fmt(v));
  const ys=Object.entries(byYear).map(([y,ps])=>[+y,ps.reduce((a,b)=>a+b,0)/ps.length]).sort((a,b)=>a[0]-b[0]);
  if(ys.length>1){
    const w=520,h=190,pad=34, lo=Math.min(...ys.map(d=>d[1]))-2, hi=Math.max(...ys.map(d=>d[1]))+2;
    const X=i=>pad+i*(w-2*pad)/(ys.length-1), Y=v=>h-pad-(v-lo)/(hi-lo)*(h-2*pad);
    const pts=ys.map((d,i)=>X(i)+","+Y(d[1])).join(" ");
    $("yearChart").innerHTML=`<svg viewBox="0 0 ${w} ${h}" style="width:100%">
      <polyline points="${pts}" fill="none" stroke="#1db954" stroke-width="3"/>
      ${ys.map((d,i)=>`<circle cx="${X(i)}" cy="${Y(d[1])}" r="4" fill="#1ed760"/>
        <text x="${X(i)}" y="${h-10}" fill="#b3b3b3" font-size="11" text-anchor="middle">${d[0]}</text>
        <text x="${X(i)}" y="${Y(d[1])-10}" fill="#fff" font-size="11" text-anchor="middle">${d[1].toFixed(0)}</text>`).join("")}
      </svg>`;
    $("yearNote").textContent=`Avg popularity moved from ${ys[0][1].toFixed(1)} (${ys[0][0]}) to ${ys[ys.length-1][1].toFixed(1)} (${ys[ys.length-1][0]}) in the current filter.`;
  } else { $("yearChart").innerHTML=`<p class="note">Pick a wider year range.</p>`; $("yearNote").textContent=""; }
  const feats=[["danceability","d"],["acousticness","ac"],["energy","e"],["valence","v"],["tempo","te"]];
  const corr=feats.map(([name,k])=>[name,pearson(rows,k)]).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
  bars($("corrChart"),corr,0.5,v=>(v>=0?"+":"")+v.toFixed(2),true);
  $("trackTable").innerHTML=[...rows].sort((a,b)=>b.s-a.s).slice(0,12).map((t,i)=>
    `<tr><td>${i+1}</td><td><b>${t.t}</b></td><td>${t.a}</td><td>${t.g}</td><td>${t.y||"—"}</td>
     <td>${fmt(t.s)}</td><td>${Math.round(t.p)}</td><td>${heartBtn(t)}</td></tr>`).join("");
}
renderTracks($("pickList"),[...DATA].sort((a,b)=>b.s-a.s).slice(0,8));
renderDashboard(); renderMyList();
</script></body></html>
"""

html = (HTML.replace("__DATA__", json.dumps(records))
            .replace("__QUALITY__", json.dumps(summary["quality"])))
with open("app/index.html", "w") as fh:
    fh.write(html)
print(f"app/index.html written ({len(html)/1024:.0f} KB, {len(records)} tracks embedded)")
