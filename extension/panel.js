const $=id=>document.getElementById(id);
const status=text=>{$('status').textContent=text};
async function run(fn){try{await fn()}catch(e){status(e.message||'Action failed.')}}
async function focused(value){
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
 if(!tab?.id)throw Error('Open a form tab and invoke the extension first.');
 const [{result}]=await chrome.scripting.executeScript({target:{tabId:tab.id},args:[value??null],func:v=>{
  const e=document.activeElement;
  if(!e||!['INPUT','TEXTAREA'].includes(e.tagName)||['password','file','hidden'].includes(e.type)||e.disabled||e.readOnly)return null;
  const label=Array.from(e.labels||[]).map(x=>x.innerText).join(' ')||e.getAttribute('aria-label')||e.placeholder;
  if(!label||/password|credit card|security code|passport|social security/i.test(label))return null;
  if(v!==null){
   const proto=e.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:HTMLInputElement.prototype;
   Object.getOwnPropertyDescriptor(proto,'value').set.call(e,v);
   e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));
  }
  return label;
 }});
 if(!result)throw Error('Focus a supported, labeled text field on the page.');
 return result;
}
$('capture').onclick=()=>run(async()=>{$('question').value=await focused(null);status('Field captured. Choose Find answer.')});
$('ask').onclick=()=>run(async()=>{
 const question=$('question').value.trim();if(!question)throw Error('Enter a question first.');
 const r=await fetch('http://127.0.0.1:8792/answer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})});
 const data=await r.json();if(!r.ok)throw Error(data.error||'Local service unavailable.');
 $('draft').value=data.draft;$('sources').replaceChildren();
 for(const f of data.sources){const li=document.createElement('li');li.textContent=f.text;$('sources').append(li)}
 status(data.mode);
});
$('fill').onclick=()=>run(async()=>{const draft=$('draft').value.trim();if(!draft)throw Error('Edit or enter a draft first.');await focused(draft);status('Field filled. Review it on the page.')});
