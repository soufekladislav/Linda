/* Fresh Search Filter v1.0.0 – reusable progressive enhancement. */
(() => {
  "use strict";
  for (const root of document.querySelectorAll("[data-fresh-search]")) {
    const input=root.querySelector('input[name="q"]'), panel=root.querySelector("[data-search-panel]");
    const status=root.querySelector("[data-search-status]"), items=root.querySelector("[data-search-items]");
    if (!input || !panel || !status || !items) continue;
    let timer, controller, revision=0;
    function cancel(){clearTimeout(timer);controller?.abort();revision++;}
    function show(open){panel.hidden=!open;input.setAttribute("aria-expanded",String(open));}
    function close(){cancel();show(false);}
    function schedule(){
      cancel();items.replaceChildren();
      const q=input.value.trim();
      if(q.length<2){show(false);return;}
      show(true);status.textContent="Hledám návrhy…";
      const version=revision;
      timer=setTimeout(async()=>{
        controller=new AbortController();
        try{
          const scope={};
          for(const node of root.querySelectorAll("[data-search-scope]")) if(node.value) scope[node.name]=node.dataset.searchScope==="number"?Number(node.value):node.value;
          const response=await fetch(root.dataset.suggestUrl,{
            method:"POST",credentials:"same-origin",cache:"no-store",
            headers:{"Content-Type":"application/json","X-CSRF-Token":root.dataset.csrf},
            body:JSON.stringify({q,...scope}),signal:controller.signal});
          if(!response.ok)throw Error();
          const data=await response.json();
          if(version!==revision)return;
          status.textContent=data.results.length?"Rychlé návrhy":"Bez rychlých návrhů. Zkus vyhledat celý seznam.";
          for(const result of data.results){
            const url=new URL(result.url,location.href);
            if(url.origin!==location.origin || !/^https?:$/.test(url.protocol))continue;
            const a=document.createElement("a");a.href=url.href;
            for(const [tag,value] of [["strong",result.title??result.sender],["span",result.subtitle??result.subject],["small",result.meta??[result.mailbox,result.folder,result.date].filter(Boolean).join(" · ")]]) {
              if(!value)continue;const node=document.createElement(tag);node.textContent=value;a.append(node);
            }
            items.append(a);
          }
        }catch(error){if(version===revision && error.name!=="AbortError")status.textContent="Návrhy nejsou dostupné. Vyhledat můžeš i tak.";}
      },250);
    }
    input.addEventListener("input",schedule);
    input.addEventListener("focus",()=>{if(panel.hidden&&input.value.trim().length>=2)schedule();});
    root.addEventListener("submit",close);
    root.addEventListener("keydown",event=>{
      if(event.key==="Escape"){event.preventDefault();close();input.focus();}
      if(event.key==="ArrowDown"&&event.target===input&&!panel.hidden){const a=items.querySelector("a");if(a){event.preventDefault();a.focus();}}
    });
    document.addEventListener("pointerdown",event=>{if(!root.contains(event.target))close();});
  }
})();
