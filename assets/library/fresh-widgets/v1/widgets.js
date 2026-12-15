/* Fresh Widgets 1.0.0. Host passes only presentation and same-origin adapter data. */
(()=>{"use strict";
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const btn=(cls,text,label)=>{const n=el("button",cls,text);n.type="button";if(label)n.setAttribute("aria-label",label);return n;};
const safePath=value=>{try{const u=new URL(value,location.origin);return u.origin===location.origin?u.pathname+u.search+u.hash:"";}catch{return "";}};
function chat(root){
 if(root.dataset.mounted)return;root.dataset.mounted="1";
 const config=root.dataset,grant=safePath(config.grantUrl),app=config.appCode;
 const title=config.title||"Fresh Chat",launcher=btn("fw-chat-launch","",title),backdrop=btn("fw-chat-backdrop","","Zavřít chat"),panel=el("aside","fw-chat-panel");
 launcher.id="fresh-widget-chat-launcher";panel.id="fresh-widget-chat-drawer";panel.hidden=true;backdrop.hidden=true;panel.setAttribute("role","dialog");panel.setAttribute("aria-label",title);launcher.setAttribute("aria-expanded","false");launcher.setAttribute("aria-controls",panel.id);
 if(config.avatar){const img=el("img");img.src=config.avatar;img.alt="";launcher.append(img);}
 launcher.append(el("span","",config.launchLabel||title));
 const handle=el("div","fw-chat-resize");handle.tabIndex=0;handle.setAttribute("role","separator");handle.setAttribute("aria-label","Šířka chatu");handle.setAttribute("aria-orientation","vertical");handle.setAttribute("aria-valuemin","360");handle.title="Tažením změň šířku, dvojklikem obnov 520 px";
 const head=el("header","fw-chat-head"),heading=el("div"),closeButton=btn("","×","Zavřít chat");closeButton.id="fresh-widget-chat-close";heading.append(el("strong","",title),el("small","","Fresh Chat"));head.append(heading,closeButton);panel.append(handle,head);
 // Optional picker is supplied only where a host needs a project selected.
 const picker=root.querySelector("[data-fw-project-picker]");if(picker){picker.hidden=false;picker.classList.add("fw-chat-context");panel.append(picker);}
 const select=picker?.querySelector("select"),container=el("div","fw-chat-body");panel.append(container);
 if(config.footerUrl&&safePath(config.footerUrl)){const a=el("a","fw-chat-foot",config.footerLabel||"Podrobnosti");a.href=safePath(config.footerUrl);panel.append(a);}
 root.append(launcher,backdrop,panel);
 const mobile=matchMedia("(max-width:760px)"),DEFAULT=520,MIN=360,MAX=1000,key="fresh.widgets.chat.width.v1."+app;
 let width=DEFAULT,active=null,drag=null,open=false,seq=0;
 try{const saved=Number(localStorage.getItem(key));if(saved>=MIN&&saved<=MAX)width=saved;}catch{}
 function max(){return Math.max(MIN,Math.min(MAX,innerWidth-80));}
 function clamp(v){return Math.max(MIN,Math.min(max(),Math.round(v)));}
 function fit(){const w=clamp(width);panel.style.setProperty("--fw-width",w+"px");handle.setAttribute("aria-valuemax",String(max()));handle.setAttribute("aria-valuenow",String(w));handle.setAttribute("aria-valuetext",w+" pixelů");const vp=window.visualViewport;panel.style.height=mobile.matches&&vp?Math.floor(vp.height)+"px":"";panel.style.top=mobile.matches&&vp?Math.max(0,vp.offsetTop)+"px":"";panel.style.maxHeight=mobile.matches&&vp?Math.floor(vp.height)+"px":"";}
 function save(){try{localStorage.setItem(key,String(width));}catch{}}
 function stop(commit=true){if(!drag)return;const d=drag;drag=null;panel.classList.remove("resizing");if(handle.hasPointerCapture(d.id))handle.releasePointerCapture(d.id);if(commit)save();else{width=d.original;fit();}}
 handle.addEventListener("pointerdown",e=>{if(mobile.matches||drag||e.button!==0||!e.isPrimary)return;e.preventDefault();handle.focus({preventScroll:true});drag={id:e.pointerId,x:e.clientX,original:panel.getBoundingClientRect().width};panel.classList.add("resizing");try{handle.setPointerCapture(e.pointerId);}catch{stop(false);}});
 handle.addEventListener("pointermove",e=>{if(drag?.id!==e.pointerId)return;width=clamp(drag.original+drag.x-e.clientX);fit();});
 handle.addEventListener("pointerup",e=>{if(drag?.id===e.pointerId)stop();});handle.addEventListener("pointercancel",()=>stop(false));handle.addEventListener("lostpointercapture",()=>stop(false));
 handle.addEventListener("dblclick",()=>{width=DEFAULT;fit();save();});handle.addEventListener("keydown",e=>{if(mobile.matches)return;const v={ArrowLeft:width+20,ArrowRight:width-20,Home:MIN,End:max(),Enter:DEFAULT}[e.key];if(v===undefined)return;e.preventDefault();width=clamp(v);fit();save();});
 window.addEventListener("resize",()=>{stop(false);fit();});window.visualViewport?.addEventListener("resize",fit);window.visualViewport?.addEventListener("scroll",fit);
 const errors={disabled:"Fresh Chat je vypnutý v serverové konfiguraci.",configuration:"Konfigurace Fresh Chatu není úplná.",user_not_enabled:"Tento účet nemá aktivovaný Fresh Chat.",no_project:"Vyber projekt pro pracovní kontext.",session_schema_missing:"Chybí databázová tabulka nebo sloupce relací Fresh Chatu.",session_database_unavailable:"Databázi relací nelze ověřit.",billing_changed:"Provozní klíč se změnil. Obnov párování.",callback_denied:"Pracovní kontext nebyl autorizován.",callback_unavailable:"Pracovní kontext není dostupný.",frame_timeout:"Fresh Chat se nepodařilo načíst.",host_auth:"Fresh Chat odmítl registraci aplikace.",origin_mismatch:"Origin aplikace neodpovídá registraci.",context_invalid:"Pracovní kontext není dostupný.",context_size:"Pracovní kontext je příliš rozsáhlý.",engine_key_rejected:"AI Engine odmítl provozní klíč.",engine_unavailable:"AI Engine není dostupný.",identity_failed:"Pracovní identitu nelze ověřit.",session_prepare:"Místní relaci nelze vytvořit.",credits:"AI Engine odmítl účtování."};
 function notice(code,status){if(!open)return;const box=el("div","fw-chat-notice",errors[code]||"Fresh Chat není dostupný nebo nemáš oprávnění.");if(config.adminUrl&&safePath(config.adminUrl)){const a=el("a","", "Ověřit připojení");a.href=safePath(config.adminUrl);box.append(el("p","","Diagnostika: "+(/^[a-z][a-z0-9_]{0,39}$/.test(code||"")?code:"host_rejected")+(Number.isInteger(status)&&status>=400?" · HTTP "+status:"")),a);}if(code!=="no_project"){const retry=btn("","Zkusit znovu");retry.addEventListener("click",mount);box.append(retry);}container.replaceChildren(box);}
 function unmount(){seq++;if(active)active.destroy();active=null;container.replaceChildren();}
 function mount(){unmount();const generation=seq;if(config.enabled==="0"){notice(config.activationError||"configuration");return;}const project=select?select.value:config.project;if(config.requireProject==="1"&&!project){notice("no_project");return;}if(!grant||!window.FreshChatConnector){notice("frame_timeout");return;}try{active=window.FreshChatConnector.mount({container,appCode:app,grantUrl:grant,mode:"drawer",csrfHeaders:config.csrf?{"X-CSRF-Token":config.csrf}:{},context:{project_id:project||null,module:config.module||"home"},onError:({code,status})=>{if(seq===generation)notice(code,status);}});}catch{notice("host_rejected");}}
 function hide(){if(!open)return;open=false;stop(false);unmount();panel.hidden=true;backdrop.hidden=true;launcher.hidden=false;launcher.setAttribute("aria-expanded","false");launcher.focus();}
 function show(){if(open)return;open=true;panel.hidden=false;backdrop.hidden=false;launcher.hidden=true;launcher.setAttribute("aria-expanded","true");fit();mount();closeButton.focus();}
 launcher.addEventListener("click",show);closeButton.addEventListener("click",hide);backdrop.addEventListener("click",hide);select?.addEventListener("change",()=>{if(open)mount();});document.addEventListener("keydown",e=>{if(open&&e.key==="Escape")hide();});window.addEventListener("pagehide",()=>{stop(false);unmount();});fit();
}
function feedback(root){
 if(root.dataset.mounted)return;root.dataset.mounted="1";const url=safePath(root.dataset.submitUrl);if(!url)return;
 const launch=btn("fw-feedback-tab","Zpětná vazba","Zpětná vazba"),dialog=el("dialog"),form=el("form"),head=el("div","fw-feedback-head"),close=btn("","×","Zavřít"),title=el("strong","","Zpětná vazba");
 dialog.setAttribute("aria-label","Zpětná vazba");launch.setAttribute("aria-haspopup","dialog");head.append(title,close);form.append(head,el("p","","Našel jsi chybu nebo máš nápad na zlepšení?"));
 const typeLabel=el("label","","Typ"),category=el("select");category.name="category";for(const [v,t] of [["bug","Chyba"],["idea","Nápad / zlepšení"],["other","Ostatní"]]){const opt=el("option","",t);opt.value=v;category.append(opt);}typeLabel.append(category);
 const msgLabel=el("label","","Poznámka"),msg=el("textarea");msg.name="message";msg.minLength=5;msg.maxLength=3000;msg.required=true;msgLabel.append(msg);
 const submit=el("button","fw-feedback-submit","Odeslat");submit.type="submit";const status=el("p");status.setAttribute("role","status");status.setAttribute("aria-live","polite");form.append(typeLabel,msgLabel,submit,status);dialog.append(form);root.classList.add("fw-feedback");root.append(launch,dialog);
 const show=()=>{if(!dialog.open)dialog.showModal();};launch.addEventListener("click",show);close.addEventListener("click",()=>dialog.close());document.querySelectorAll("[data-fw-feedback-open]").forEach(b=>b.addEventListener("click",show));
 let id=null,last=null,pending=false;form.addEventListener("submit",async e=>{e.preventDefault();if(pending)return;const message=msg.value.trim(),value=JSON.stringify({category:category.value,message});if(message.length<5||message.length>3000)return;if(!id||value!==last){id=crypto.randomUUID();last=value;}pending=true;submit.disabled=true;status.textContent="Odesílám…";try{const res=await fetch(url,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRF-Token":root.dataset.csrf||""},body:JSON.stringify({category:category.value,message,source_id:id})});const data=await res.json();if(!res.ok||data.ok!==true)throw Error();if(msg.value.trim()===message&&category.value===JSON.parse(value).category){msg.value="";id=null;last=null;}status.textContent="Děkujeme. Podnět byl uložen u Karla.";}catch{status.textContent="Uložení se nepodařilo potvrdit. Text zůstává, můžeš odeslat znovu.";}finally{pending=false;submit.disabled=false;}});
}
function init(){document.querySelectorAll("[data-fw-chat]").forEach(chat);document.querySelectorAll("[data-fw-feedback]").forEach(feedback);}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();
