
document.addEventListener('click',e=>{
 const a=e.target.closest('a[href]');if(!a)return;
 const name=a.getAttribute('href'),raw=document.getElementById('companion-files');
 if(!raw)return;const files=JSON.parse(raw.textContent),spec=files[name];if(!Object.prototype.hasOwnProperty.call(files,name)||!spec)return;
 e.preventDefault();const data=Uint8Array.from(atob(spec.base64),c=>c.charCodeAt(0));
 const url=URL.createObjectURL(new Blob([data],{type:spec.mime})),link=document.createElement('a');link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),2000);toast('Download prepared: '+name);
});
