// NAV
document.querySelectorAll(".bottom-nav a").forEach(a=>{if(location.pathname===a.getAttribute("href"))a.classList.add("active")});
const messages=document.querySelector(".messages"); if(messages)setTimeout(()=>messages.remove(),4200);

// DARK MODE
const storedTheme=localStorage.getItem("smarttravel-theme"); if(storedTheme)document.documentElement.dataset.theme=storedTheme;
function updateThemeIcon(){document.querySelectorAll(".theme-toggle,.mobile-theme-toggle").forEach(button=>{const icon=button.querySelector(".theme-icon");if(icon)icon.textContent=document.documentElement.dataset.theme==="dark"?"☀":"☾"})}
updateThemeIcon();
document.querySelectorAll(".theme-toggle,.mobile-theme-toggle").forEach(button=>button.addEventListener("click",()=>{const next=document.documentElement.dataset.theme==="dark"?"light":"dark";document.documentElement.dataset.theme=next;localStorage.setItem("smarttravel-theme",next);updateThemeIcon();if(window.Chart){Chart.defaults.color=next==="dark"?"#F1F5F9":"#2B2B2B";Chart.defaults.borderColor=next==="dark"?"#334155":"rgba(43,43,43,.12)";Object.values(Chart.instances||{}).forEach(chart=>chart.update())}}));

// FAVORITES
function updateSavedCounters(){
  const favCountEl=document.querySelector("#favorites-count");
  const wishCountEl=document.querySelector("#wishlist-count");
  const totalCountEl=document.querySelector("#saved-total-count");
  const favCards=document.querySelectorAll('#favorites [data-saved-item="favorite"]').length;
  const wishCards=document.querySelectorAll('#wishlist [data-saved-item="wishlist"]').length;
  if(favCountEl)favCountEl.textContent=favCards;
  if(wishCountEl)wishCountEl.textContent=wishCards;
  if(totalCountEl)totalCountEl.textContent=favCards+wishCards;
}
function ensureSavedEmptyState(gridId,kind){
  const grid=document.getElementById(gridId);
  if(!grid||grid.querySelector("[data-saved-item]")||grid.querySelector(".saved-empty-state"))return;
  const isFav=kind==="favorite";
  const empty=document.createElement("div");
  empty.className="empty-state card saved-empty-state";
  empty.innerHTML=`<p class="eyebrow">${isFav?"YOUR COLLECTION IS WAITING":"DREAM DESTINATIONS"}</p><h3>${isFav?"No Saved Places Yet":"Your Wishlist Is Empty"}</h3><p>${isFav?"Save destinations you fall in love with while exploring, and find them neatly organized right here.":"Add places you hope to visit soon along with notes and target travel dates."}</p><a class="btn-primary" href="/explore/">Explore Destinations <span>→</span></a>`;
  grid.appendChild(empty);
}
async function toggleJson(button){
  const url=button.dataset.url;if(!url)return;
  const res=await fetch(url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")}});
  if(res.redirected && res.url.includes("/login/")){location.href=res.url;return}
  if(res.status===401||res.status===403){location.href="/login/";return}
  if(res.ok){
    const data=await res.json();
    const removeKind=button.dataset.savedRemove;
    if(removeKind&&!data.saved){
      const card=button.closest("[data-saved-item]");
      if(card){
        const gridId=removeKind==="favorite"?"favorites":"wishlist";
        card.remove();
        updateSavedCounters();
        ensureSavedEmptyState(gridId,removeKind);
        return;
      }
    }
    button.classList.toggle("active",data.saved);
    if(!button.dataset.savedRemove){button.textContent=data.saved?"♥":"♡"}
  }
}
document.querySelectorAll(".favorite-button,.wishlist-button").forEach(b=>b.addEventListener("click",e=>{e.preventDefault();toggleJson(b)}));
function getCookie(name){const value=`; ${document.cookie}`;const parts=value.split(`; ${name}=`);if(parts.length===2)return parts.pop().split(";").shift()}
document.querySelectorAll("img").forEach(image=>{image.addEventListener("error",()=>{if(!image.dataset.fallback){image.dataset.fallback="true";image.src="/static/images/hero-smarttravel.jpg"}},{once:false})})

// FILTERS
document.querySelector(".filter-toggle")?.addEventListener("click",()=>document.querySelector(".filter-panel")?.classList.toggle("open"));
document.querySelectorAll("[data-tab]").forEach(t=>t.addEventListener("click",()=>{document.querySelectorAll("[data-tab]").forEach(x=>{x.classList.remove("active");x.setAttribute("aria-selected","false")});t.classList.add("active");t.setAttribute("aria-selected","true");document.querySelectorAll(".saved-tab").forEach(p=>p.hidden=true);document.getElementById(t.dataset.tab).hidden=false}));
const profilePicture=document.querySelector("#profile-picture");profilePicture?.addEventListener("change",()=>{const file=profilePicture.files[0];if(file){const preview=document.querySelector("#profile-preview");if(preview.tagName==="IMG")preview.src=URL.createObjectURL(file)}});

// ITINERARY
document.querySelectorAll(".timeline-header, .itinerary-day-header").forEach(header=>{
  header.addEventListener("click",e=>{
    if(e.target.closest(".day-tools"))return;
    const day=header.closest(".timeline-day, .itinerary-day-card");
    if(!day)return;
    const open=day.classList.toggle("open");
    header.setAttribute("aria-expanded",open?"true":"false");
  });
  header.addEventListener("keydown",e=>{
    if(e.key==="Enter"||e.key===" "){e.preventDefault();header.click()}
  });
});
function modal(title,fields,submitText,onSubmit){
  const old=document.querySelector(".modal-backdrop");if(old)old.remove();
  const box=document.createElement("div");box.className="modal-backdrop";box.innerHTML=`<div class="card modal" role="dialog" aria-modal="true" aria-label="${title}"><div class="section-heading"><h2>${title}</h2><button type="button" class="icon-button modal-close" aria-label="Close">×</button></div><form><div class="modal-fields">${fields}</div><button class="btn-primary" type="submit">${submitText} →</button></form></div>`;
  document.body.append(box);const form=box.querySelector("form");box.querySelector(".modal-close").onclick=()=>box.remove();box.addEventListener("click",e=>{if(e.target===box)box.remove()});document.addEventListener("keydown",function esc(e){if(e.key==="Escape"){box.remove();document.removeEventListener("keydown",esc)}});box.querySelector("input,select,textarea")?.focus();form.onsubmit=e=>{e.prevent();onSubmit(new FormData(form));box.remove()};
}
document.querySelectorAll(".edit-day").forEach(b=>b.onclick=()=>modal("Edit day",`<label>Day title<input class="form-control" name="title" value="${b.dataset.title}" required></label>`,"Save",async data=>{data.set("action","edit");data.set("id",b.dataset.id);await postForm(b.dataset.url,data);location.reload()}));
document.querySelectorAll(".delete-day").forEach(b=>b.onclick=()=>{if(confirm("Delete this day and its stops?")){const d=new FormData();d.set("action","delete");d.set("id",b.dataset.id);postForm(b.dataset.url,d).then(()=>location.reload())}});
document.querySelector("#add-day")?.addEventListener("click",e=>{modal("Add a day",`<label>Day title<input class="form-control" name="title" value="Day ${document.querySelectorAll(".timeline-day, .itinerary-day-card").length+1}" required></label>`,"Add",async d=>{d.set("action","add");await postForm(e.currentTarget.dataset.url,d);location.reload()})});
document.querySelectorAll(".add-item").forEach(b=>b.onclick=()=>modal("Add a stop",`<label>Place<input class="form-control" name="place" required></label><label>Slot<select class="form-control" name="slot"><option>morning</option><option>afternoon</option><option>evening</option></select></label><label>Description<textarea class="form-control" name="description"></textarea></label><label>Cost (PKR)<input class="form-control" type="number" name="cost" min="0" value="0"></label>`,"Add",async d=>{d.set("action","add");d.set("day",b.dataset.day);await postForm(b.dataset.url,d);location.reload()}));
document.querySelectorAll(".item-edit").forEach(b=>b.onclick=()=>{
  modal("Edit stop",`<label>Place<input class="form-control" name="place" value="${b.dataset.place.replaceAll('"',"&quot;")}" required></label><label>Slot<select class="form-control" name="slot"><option value="morning" ${b.dataset.slot==="morning"?"selected":""}>Morning</option><option value="afternoon" ${b.dataset.slot==="afternoon"?"selected":""}>Afternoon</option><option value="evening" ${b.dataset.slot==="evening"?"selected":""}>Evening</option></select></label><label>Description<textarea class="form-control" name="description">${b.dataset.description||""}</textarea></label><label>Cost (PKR)<input class="form-control" type="number" name="cost" min="0" value="${b.dataset.cost||0}"></label>`,"Save",async d=>{d.set("action","edit");d.set("id",b.dataset.id);d.set("day",b.dataset.day);await postForm(b.dataset.url,d);location.reload()});
});
document.querySelectorAll(".item-delete").forEach(b=>b.onclick=()=>{
  if(confirm("Delete this activity?")){
    const d=new FormData();d.set("action","delete");d.set("id",b.dataset.id);postForm(b.dataset.url,d).then(()=>location.reload());
  }
});

document.querySelectorAll(".activity-period").forEach(period=>{
  if(!period.querySelector(".ai-activity-card")&&!period.querySelector(".empty-period")){
    const empty=document.createElement("p");
    empty.className="empty-period";
    empty.textContent="No activity planned.";
    period.appendChild(empty);
  }
});
async function postForm(url,data){return fetch(url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")},body:data})}
document.querySelectorAll(".trip-delete").forEach(b=>b.onclick=()=>{if(confirm("Delete this trip?"))fetch(b.dataset.url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")}}).then(r=>{if(r.ok)location.href="/trips/"})});
document.querySelector(".trip-save")?.addEventListener("click",async e=>{const b=e.currentTarget;b.disabled=true;b.innerHTML='<span class="spinner"></span>';const r=await fetch(b.dataset.url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")}});if(r.ok){b.innerHTML="Saved ✓";b.disabled=false}});
document.querySelector(".share-link")?.addEventListener("click",async e=>{await navigator.clipboard.writeText(e.currentTarget.dataset.link);e.currentTarget.textContent="Copied!"});
const interestHidden=document.querySelector("#trip-interests");document.querySelectorAll(".interest-field input[name=interest]").forEach(x=>{x.addEventListener("change",()=>{const values=[...document.querySelectorAll(".interest-field input[name=interest]:checked")].map(i=>i.value);if(interestHidden)interestHidden.value=values.join(",")})});

// CHARTS
if(window.Chart){
const dark=document.documentElement.dataset.theme==="dark";
const text=dark?"#F1F5F9":"#2B2B2B";
Chart.defaults.color=text;
Chart.defaults.borderColor=dark?"#334155":"rgba(43,43,43,.12)";
const pie=document.querySelector("#budget-pie");
if(pie&&pie.dataset.values){
  new Chart(pie,{
    type:"doughnut",
    data:{
      labels:["Transport","Stay","Food","Activities"],
      datasets:[{data:pie.dataset.values.split(",").map(Number),backgroundColor:["#E25B3E","#60A5FA","#2DD4BF","#F59E0B"],borderWidth:0}]
    },
    options:{
      responsive:true,
      maintainAspectRatio:false,
      plugins:{legend:{position:"bottom",labels:{color:text,usePointStyle:true}}},
      cutout:"68%"
    }
  });
}
const bar=document.querySelector("#budget-bar");
if(bar){
  new Chart(bar,{
    type:"bar",
    data:{
      labels:["Planned","Budget"],
      datasets:[{data:[Number(bar.dataset.planned||0),Number(bar.dataset.budget||0)],backgroundColor:["#60A5FA","#E25B3E"],borderRadius:8,borderSkipped:false}]
    },
    options:{
      responsive:true,
      maintainAspectRatio:false,
      plugins:{legend:{display:false}},
      scales:{
        x:{ticks:{color:text},grid:{display:false}},
        y:{beginAtZero:true,ticks:{color:text},grid:{color:dark?"#334155":"rgba(43,43,43,.08)"}}
      }
    }
  });
}
}

// WEATHER
document.querySelectorAll("[data-weather]").forEach(el=>{el.classList.remove("loading-state")});

// MAP
if(window.L){
const mapEl=document.querySelector("#destination-map");if(mapEl){const lat=+mapEl.dataset.lat,lon=+mapEl.dataset.lon,m=L.map(mapEl).setView([lat,lon],10);L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{attribution:"© OpenStreetMap"}).addTo(m);L.marker([lat,lon]).addTo(m).bindPopup(mapEl.dataset.name);mapEl.dataset.attractions.split(";").filter(Boolean).forEach(row=>{const [name,a,b]=row.split("|");if(a&&b)L.marker([+a,+b]).addTo(m).bindPopup(name)})}
const tripMap=document.querySelector("#trip-map");if(tripMap){const lat=+tripMap.dataset.lat,lon=+tripMap.dataset.lon,m=L.map(tripMap).setView([lat,lon],7);L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{attribution:"© OpenStreetMap"}).addTo(m);const points=[[lat,lon]];L.marker([lat,lon]).addTo(m).bindPopup(tripMap.dataset.name);(tripMap.dataset.stops||"").split(";").filter(Boolean).forEach((row,index)=>{const parts=row.split("|");const name=parts[0],a=Number(parts[1]),b=Number(parts[2]);if(name&&Number.isFinite(a)&&Number.isFinite(b)){points.push([a,b]);L.marker([a,b],{title:name}).addTo(m).bindPopup(`${index+1}. ${name}`)}});if(points.length>1){const bounds=L.latLngBounds(points);m.fitBounds(bounds,{padding:[24,24]})}}}

// PACKING
document.querySelectorAll(".packing-toggle").forEach(x=>x.onchange=()=>fetch(x.dataset.url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")}}).then(r=>r.json()).then(d=>{const progress=document.querySelector(".progress span");if(progress)progress.style.width=d.progress+"%";location.reload()}));
document.querySelector(".add-packing")?.addEventListener("submit",e=>{e.prevent();const d=new FormData(e.currentTarget);d.set("action","add");postForm(e.currentTarget.dataset.url,d).then(()=>location.reload())});
document.querySelectorAll(".delete-packing").forEach(b=>b.onclick=()=>{const d=new FormData();d.set("action","delete");d.set("id",b.dataset.id);postForm(b.dataset.url,d).then(()=>location.reload())});
document.querySelector(".regenerate-packing")?.addEventListener("click",e=>fetch(e.currentTarget.dataset.url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")}}).then(()=>location.reload()));

// REVIEWS
document.querySelectorAll(".password-wrap").forEach(w=>w.querySelector(".show-password")?.addEventListener("click",e=>{const input=w.querySelector("input");input.type=input.type==="password"?"text":"password";e.currentTarget.textContent=input.type==="password"?"Show":"Hide"}));
document.querySelectorAll(".submit-spinner").forEach(b=>b.closest("form")?.addEventListener("submit",()=>{b.disabled=true;b.innerHTML='<span class="spinner"></span> Saving...'}));
const compareA=document.querySelector("#compare-a"),compareB=document.querySelector("#compare-b");function renderCompare(){if(!compareA||!compareB||!compareA.value||!compareB.value)return;const result=document.querySelector("#compare-result");const card=o=>{const opt=o.options[o.selectedIndex];return `<article class="card compare-card"><img src="${opt.dataset.image}" alt="${opt.dataset.name}"><div><h2>${opt.dataset.name}</h2><table><tr><td>Cost per day</td><td>PKR ${opt.dataset.cost}</td></tr><tr><td>Budget</td><td>${opt.dataset.budget}</td></tr><tr><td>Best season</td><td>${opt.dataset.season}</td></tr></table></div></article>`};result.innerHTML=card(compareA)+card(compareB)}
compareA?.addEventListener("change",renderCompare);compareB?.addEventListener("change",renderCompare);

// PASSWORD VISIBILITY
document.querySelectorAll(".password-toggle").forEach(button=>{
  button.addEventListener("click",()=>{
    const input=button.parentElement.querySelector(".password-input");
    if(!input)return;
    const show=input.type==="password";
    input.type=show?"text":"password";
    button.setAttribute("aria-label",show?"Hide password":"Show password");
  });

});

// ACCOUNT SIDEBAR
document.querySelectorAll(".sidebar-mobile-toggle").forEach(button=>{
  button.addEventListener("click",()=>{
    const layout=button.closest(".account-layout");
    if(!layout)return;
    const open=layout.classList.toggle("sidebar-open");
    document.body.classList.toggle("sidebar-open",open);
    button.setAttribute("aria-expanded",open?"true":"false");
  });
});
document.querySelectorAll(".sidebar-backdrop").forEach(backdrop=>{
  backdrop.addEventListener("click",()=>{
    const layout=backdrop.closest(".account-layout");
    layout?.classList.remove("sidebar-open");
    document.body.classList.remove("sidebar-open");
    layout?.querySelector(".sidebar-mobile-toggle")?.setAttribute("aria-expanded","false");
  });
});
document.querySelectorAll(".sidebar-links a").forEach(link=>link.addEventListener("click",()=>{
  link.closest(".account-layout")?.classList.remove("sidebar-open");
  document.body.classList.remove("sidebar-open");
}));
document.addEventListener("keydown",event=>{
  if(event.key==="Escape"){document.querySelectorAll(".account-layout.sidebar-open").forEach(layout=>layout.classList.remove("sidebar-open"));document.body.classList.remove("sidebar-open")}
});

// MY TRIPS
const tripSearch=document.querySelector("#trip-search");
const tripStatus=document.querySelector("#trip-status-filter");
const tripSort=document.querySelector("#trip-sort");
const tripGrid=document.querySelector("#trip-grid");
function filterTrips(){
  if(!tripGrid)return;
  const cards=[...tripGrid.querySelectorAll(".premium-trip-card")];
  if(!cards.length)return;
  const term=(tripSearch?.value||"").toLowerCase().trim();
  const status=tripStatus?.value||"";
  let visible=0;
  cards.forEach(card=>{
    const matchesSearch=!term||(card.dataset.name||"").includes(term);
    const matchesStatus=!status||card.dataset.status===status||card.dataset.plan===status;
    card.hidden=!(matchesSearch&&matchesStatus);
    if(matchesSearch&&matchesStatus)visible++;
  });
  const sortVal=tripSort?.value||"start";
  cards.slice().sort((a,b)=>{
    if(sortVal==="oldest")return Number(a.dataset.created)-Number(b.dataset.created);
    if(sortVal==="newest")return Number(b.dataset.created)-Number(a.dataset.created);
    if(sortVal==="budget_desc")return Number(b.dataset.budget)-Number(a.dataset.budget);
    if(sortVal==="budget_asc")return Number(a.dataset.budget)-Number(b.dataset.budget);
    return Number(a.dataset.start)-Number(b.dataset.start);
  }).forEach(card=>tripGrid.appendChild(card));
  let empty=tripGrid.querySelector(".trip-no-results");
  if(!visible){
    if(!empty){empty=document.createElement("div");empty.className="empty-state card trip-no-results";empty.innerHTML="<h2>No trips match your search</h2><p>Try another trip name, destination, or clear the filters.</p>";tripGrid.appendChild(empty)}
  }else empty?.remove();
}
tripSearch?.addEventListener("input",filterTrips);
tripStatus?.addEventListener("change",filterTrips);
tripSort?.addEventListener("change",filterTrips);

// CHATBOT
const chatComposer=document.querySelector("#chat-composer");
const chatArea=document.querySelector("#chat-message-area");
const clearConvBtn=document.querySelector("#clear-conversation");

function appendInlineMarkdown(parent,text){
  const tokenRegex=/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)|\*\*(.+?)\*\*|__(.+?)__|`([^`]+)`|\*([^*]+?)\*|(https?:\/\/[^\s<]+)/g;
  let lastIndex=0;
  let match;
  while((match=tokenRegex.exec(text))!==null){
    if(match.index>lastIndex){
      parent.appendChild(document.createTextNode(text.slice(lastIndex,match.index)));
    }
    if(match[1]&&match[2]){
      const a=document.createElement("a");
      a.href=match[2];a.textContent=match[1];a.target="_blank";a.rel="noopener noreferrer";
      parent.appendChild(a);
    }else if(match[3]||match[4]){
      const strong=document.createElement("strong");
      strong.textContent=match[3]||match[4];
      parent.appendChild(strong);
    }else if(match[5]){
      const code=document.createElement("code");
      code.textContent=match[5];
      parent.appendChild(code);
    }else if(match[6]){
      const em=document.createElement("em");
      em.textContent=match[6];
      parent.appendChild(em);
    }else if(match[7]){
      const url=match[7].replace(/[.,!?;:]+$/,"");
      const trailing=match[7].slice(url.length);
      const a=document.createElement("a");
      a.href=url;a.textContent=url;a.target="_blank";a.rel="noopener noreferrer";
      parent.appendChild(a);
      if(trailing)parent.appendChild(document.createTextNode(trailing));
    }
    lastIndex=tokenRegex.lastIndex;
  }
  if(lastIndex<text.length){
    parent.appendChild(document.createTextNode(text.slice(lastIndex)));
  }
}

function formatChatText(text){
  const fragment=document.createDocumentFragment();
  const lines=String(text||"").replace(/\r/g,"").split("\n");
  let list=null;
  let listType=null;

  function flushList(){
    list=null;listType=null;
  }

  lines.forEach(rawLine=>{
    const trimmed=rawLine.trim();
    if(!trimmed){
      flushList();
      return;
    }
    if(/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)){
      flushList();
      fragment.appendChild(document.createElement("hr"));
      return;
    }
    const headingMatch=/^(#{1,4})\s+(.+)$/.exec(trimmed);
    if(headingMatch){
      flushList();
      const level=headingMatch[1].length;
      const headingText=headingMatch[2].replace(/\*\*(.*?)\*\*/g,"$1").trim();
      const el=document.createElement(level<=2?"h3":"h4");
      if(/^day\s+\d+/i.test(headingText))el.className="chat-itinerary-day";
      appendInlineMarkdown(el,headingText);
      fragment.appendChild(el);
      return;
    }
    const bullet=/^(?:[-*•])\s+(.+)$/.exec(trimmed);
    const number=/^(\d+)[.)]\s+(.+)$/.exec(trimmed);
    if(bullet||number){
      const type=bullet?"ul":"ol";
      if(listType!==type){
        list=document.createElement(type);
        fragment.appendChild(list);
        listType=type;
      }
      const item=document.createElement("li");
      appendInlineMarkdown(item,bullet?bullet[1]:number[2]);
      list.appendChild(item);
      return;
    }
    const quote=/^>\s?(.*)$/.exec(trimmed);
    if(quote){
      flushList();
      const bq=document.createElement("blockquote");
      appendInlineMarkdown(bq,quote[1]);
      fragment.appendChild(bq);
      return;
    }
    flushList();
    if(/^\*{0,2}day\s+\d+\s*[:–—-]/i.test(trimmed)){
      const dayHead=document.createElement("h4");
      dayHead.className="chat-itinerary-day";
      appendInlineMarkdown(dayHead,trimmed.replace(/^\*\*(.*?)\*\*$/,"$1"));
      fragment.appendChild(dayHead);
      return;
    }
    const p=document.createElement("p");
    appendInlineMarkdown(p,trimmed);
    fragment.appendChild(p);
  });
  return fragment;
}

function scrollChatToBottom(){
  if(!chatArea)return;
  chatArea.scrollTop=chatArea.scrollHeight;
}

function appendChat(role,text){
  if(!chatArea)return;
  const message=document.createElement("div");
  message.className=`chat-message ${role}`;
  const avatar=document.createElement("div");
  avatar.className="chat-avatar";
  avatar.setAttribute("aria-hidden","true");
  avatar.textContent=role==="assistant"?"✦":"You";
  const bubble=document.createElement("div");
  bubble.className="chat-bubble";
  if(role==="assistant"){
    const formatted=document.createElement("div");
    formatted.className="chat-formatted";
    formatted.appendChild(formatChatText(text));
    bubble.appendChild(formatted);
  }else{
    const p=document.createElement("p");
    p.textContent=text;
    bubble.appendChild(p);
  }
  message.append(avatar,bubble);
  chatArea.appendChild(message);
  scrollChatToBottom();
  clearConvBtn?.classList.remove("is-empty");
}

document.querySelectorAll(".chat-message.assistant .chat-bubble").forEach(bubble=>{
  const raw=bubble.querySelector(".chat-raw-source");
  const target=bubble.querySelector(".chat-formatted")||bubble;
  if(raw){
    target.replaceChildren(formatChatText(raw.value||raw.textContent));
    raw.remove();
  }else{
    const source=bubble.querySelector("p");
    if(source)bubble.replaceChildren(formatChatText(source.textContent));
  }
});
if(chatArea&&!chatArea.classList.contains("hidden")){
  scrollChatToBottom();
}

chatComposer?.addEventListener("submit",async event=>{
  event.preventDefault();
  const input=chatComposer.querySelector("input[name=message]");
  const message=input.value.trim();
  if(!message)return;
  document.querySelector("#chat-welcome")?.classList.add("hidden");
  chatArea?.classList.remove("hidden");
  chatArea?.classList.add("active");
  appendChat("user",message);
  input.value="";
  const submit=chatComposer.querySelector("button[type=submit]");
  input.disabled=true;
  if(submit){submit.disabled=true;submit.classList.add("is-loading")}
  const loading=document.createElement("div");
  loading.className="chat-message assistant chat-loading";
  loading.innerHTML='<div class="chat-avatar" aria-hidden="true">✦</div><div class="chat-bubble"><div class="chat-typing"><span class="spinner chat-spinner"></span><span>Thinking about your trip...</span></div></div>';
  chatArea.appendChild(loading);
  scrollChatToBottom();
  const data=new FormData();data.set("message",message);
  try{
    const response=await fetch(chatComposer.dataset.url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")},body:data});
    const result=await response.json();
    loading.remove();
    if(!response.ok)appendChat("assistant",result.error||"Sorry, I could not answer that question.");
    else appendChat("assistant",result.answer);
  }catch(error){
    loading.remove();
    appendChat("assistant","Sorry, I could not connect to the SmartTravel assistant.");
  }finally{
    input.disabled=false;
    if(submit){submit.disabled=false;submit.classList.remove("is-loading")}
    input.focus();
  }
});
document.querySelectorAll("#chat-suggestions button").forEach(button=>button.addEventListener("click",()=>{
  const input=document.querySelector("#chat-input");
  if(input){input.value=button.dataset.message;chatComposer?.requestSubmit()}
}));
clearConvBtn?.addEventListener("click",async event=>{
  const response=await fetch(event.currentTarget.dataset.url,{method:"POST",headers:{"X-CSRFToken":getCookie("csrftoken")}});
  if(response.ok){
    chatArea?.querySelectorAll(".chat-message").forEach(message=>message.remove());
    chatArea?.classList.add("hidden");
    chatArea?.classList.remove("active");
    document.querySelector("#chat-welcome")?.classList.remove("hidden");
    clearConvBtn.classList.add("is-empty");
  }
});
