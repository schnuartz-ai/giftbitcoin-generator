"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import QRCode from "qrcode";
import { inspectGift, blitzGiftId } from "./gift-data";
import styles from "./gift.module.css";

type Lang = "de" | "en";
type Details = { amount?: number; expiry?: string; kind: "cashu" | "blitz" | "unknown"; expired?: boolean; unit?: string; fetched?: boolean };
type Position = { x: number; y: number; size: number; rotation: number };
const templates = [{id:"bitcoin",de:"Bitcoin",en:"Bitcoin"},{id:"geburtstag",de:"Geburtstag",en:"Birthday"},{id:"weihnachten",de:"Weihnachten",en:"Christmas"}] as const;
const words = {
 de: {title:"Bitcoin-Gutschein schön gestalten",intro:"Wähle ein Motiv, füge einen oder mehrere Geschenklinks ein und erstelle ein druckfertiges PDF.",choose:"1. Vorlage auswählen",upload:"Eigenes Bild hochladen",link:"2. Geschenklinks oder Cashu-Tokens",placeholder:"Einen Link oder Token pro Zeile einfügen",private:"QR-Codes und PDF werden in deinem Browser erstellt. Bei Blitz wird nur die Geschenk-ID über ClavaStack an Blitz übermittelt. Wer einen QR-Code sieht, kann das Geschenk einlösen.",amount:"Gemeinsamer Betrag in Sats (optional)",expiry:"Gemeinsames Ablaufdatum (optional)",fallback:"Diese Angaben gelten für alle Gutscheine, deren Betrag oder Ablauf nicht automatisch erkannt wird. Erkannte Werte haben Vorrang.",expiryHelp:"Bei Blitz findest du die Frist in der App. Ein gewöhnlicher Cashu-Token enthält kein allgemeines Ablaufdatum.",image:"Vorschau",download:"Druck-PDF herunterladen",print:"PDF öffnen und drucken",position:"QR-Code positionieren",horizontal:"Horizontal",vertical:"Vertikal",size:"Größe",rotation:"Drehung",error:"Das PDF konnte nicht erstellt werden. Prüfe die Links und versuche es erneut.",invalid:"Bitte lade ein PNG-, JPEG- oder WebP-Bild bis 10 MB hoch.",open:"Vorlage in Canva bearbeiten",scan:"Prüfe jeden QR-Code mit der passenden Wallet, bevor du die Gutscheine verschenkst. Cashu benötigt eine Cashu-kompatible Wallet; Blitz-Geschenke werden in Blitz eingelöst.",date:"Einlösen bis",sats:"Sats",preview:"Gib mindestens einen Geschenklink ein, um die Vorschau zu sehen.",lines:"Ein Link pro Zeile. Alle Gutscheine verwenden dieselbe Vorlage.",sheet:"Querformat: bis zu zwei Gutscheine pro A4-Seite; Hochformat: ein Gutschein pro Seite. Weitere Links erzeugen weitere Seiten.",duplicate:"Derselbe Link steht mehrfach in der Liste. Verwende für jedes Geschenk einen eigenen Link: Ein Geschenk kann nur einmal eingelöst werden.",limit:"Bitte höchstens 20 Links gleichzeitig eingeben.",wait:"Geschenkdaten werden abgerufen …",select:"Gutschein in der Vorschau",gift:"Gutschein",unknown:"Betrag und Ablauf nicht erkannt",cashu:"Cashu-Betrag aus Token; Einlösbarkeit nicht geprüft",blitz:"Blitz-Geschenk",expired:"Abgelaufen laut Blitz",lookup:"Abruf nicht möglich – Angaben aus der Wallet übernehmen",unit:"Einheit ist nicht Sats",popup:"Das Browserfenster wurde blockiert. Bitte Pop-ups erlauben oder das PDF herunterladen und drucken.",processing:"PDF wird erstellt …",invalidAmount:"Bitte einen positiven ganzzahligen Betrag in Sats eingeben.",pdfHint:"A4 bei tatsächlicher Größe/100 % drucken. Die lange Kante misst 15 cm; gefaltet etwa 10 cm."},
 en: {title:"Design your Bitcoin gift",intro:"Choose a design, add one or more gift links, and create a print-ready PDF.",choose:"1. Choose a template",upload:"Upload your own image",link:"2. Gift links or Cashu tokens",placeholder:"Paste one link or token per line",private:"QR codes and PDF are created in your browser. For Blitz, only the gift ID is sent via ClavaStack to Blitz. Anyone who sees a QR code can redeem the gift.",amount:"Shared amount in sats (optional)",expiry:"Shared expiry date (optional)",fallback:"These values apply to any gift whose amount or expiry cannot be detected. Detected values take precedence.",expiryHelp:"Find the expiry time in Blitz. An ordinary Cashu token has no general expiry date.",image:"Preview",download:"Download print PDF",print:"Open and print PDF",position:"Position QR code",horizontal:"Horizontal",vertical:"Vertical",size:"Size",rotation:"Rotation",error:"The PDF could not be created. Check the links and try again.",invalid:"Please upload a PNG, JPEG or WebP image up to 10 MB.",open:"Edit template in Canva",scan:"Test each QR code with the appropriate wallet before gifting. Cashu requires a compatible wallet; Blitz gifts are redeemed in Blitz.",date:"Redeem by",sats:"sats",preview:"Enter at least one gift link to see the preview.",lines:"One link per line. All vouchers use the same template.",sheet:"Landscape: up to two vouchers per A4 page; portrait: one voucher per page. Additional links create more pages.",duplicate:"The same link appears more than once. Use a different link for each gift: a gift can only be redeemed once.",limit:"Please enter at most 20 links at a time.",wait:"Retrieving gift details …",select:"Voucher to preview",gift:"Voucher",unknown:"Amount and expiry not detected",cashu:"Cashu amount read from token; redeemability not checked",blitz:"Blitz gift",expired:"Expired according to Blitz",lookup:"Lookup unavailable – copy the details from your wallet",unit:"Unit is not sats",popup:"The browser blocked the new window. Allow pop-ups, or download and print the PDF.",processing:"Creating PDF …",invalidAmount:"Enter a positive whole number of sats.",pdfHint:"Print on A4 at actual size (100%). The long edge is 15 cm; folded, about 10 cm."}
};
const ASSET = "/giftbitcoin-generator/";
const templateImage=(id:string,locale:Lang)=>`${ASSET}${locale==="en"?"en/":""}${id}.png`;

async function giftDetails(link: string, signal: AbortSignal): Promise<Details> {
 const info=inspectGift(link);
 if(info.kind!=="blitz") return info;
 const id=blitzGiftId(link); if(!id) return info;
 try {
  const response=await fetch("/api/giftbitcoin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id}),signal,cache:"no-store"});
  if(!response.ok) return info;
  const data=await response.json();
  const timestamp=typeof data.expireTime==="number" && Number.isFinite(data.expireTime) ? data.expireTime : null;
  let expiry:string|undefined;
  if(timestamp && !Number.isNaN(new Date(timestamp).getTime())) { const d=new Date(timestamp); expiry=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`; }
  return {kind:"blitz",fetched:true,amount:data.denomination==="BTC" && Number.isSafeInteger(data.amount) && data.amount>0 ? data.amount : undefined,expiry,expired:timestamp ? timestamp<=Date.now() : false};
 } catch { return info; }
}

async function drawVoucher(canvas: HTMLCanvasElement, imageUrl: string, custom: boolean, link: string, details: Details, fallbackAmount: string, fallbackExpiry: string, pos: Position, locale: Lang) {
 const bg=new Image();bg.src=imageUrl;await bg.decode();
 if(bg.naturalWidth * bg.naturalHeight > 32000000) throw new Error("image too large");
 canvas.width=bg.naturalWidth;canvas.height=bg.naturalHeight;
 const ctx=canvas.getContext("2d");if(!ctx) throw new Error("no canvas");ctx.drawImage(bg,0,0);
 if(link) {
  const qr=document.createElement("canvas");await QRCode.toCanvas(qr,link,{errorCorrectionLevel:"M",margin:4,width:1024});
  const qsize=canvas.width*pos.size/100;ctx.save();ctx.translate(canvas.width*pos.x/100,canvas.height*pos.y/100);ctx.rotate(pos.rotation*Math.PI/180);ctx.imageSmoothingEnabled=false;ctx.drawImage(qr,-qsize/2,-qsize/2,qsize,qsize);ctx.restore();
 }
 if(!custom) {
  ctx.save();ctx.translate(canvas.width*.813,canvas.height*.699);ctx.rotate(Math.PI);ctx.fillStyle="#fff";ctx.fillRect(-canvas.width*.158,-canvas.height*.099,canvas.width*.316,canvas.height*.198);ctx.fillStyle="#17202b";ctx.textAlign="center";ctx.textBaseline="middle";ctx.font=`600 ${Math.round(canvas.width*.018)}px sans-serif`;
  ctx.fillText(locale==="de"?"Gutschein einlösen":"Redeem your gift",0,-canvas.height*.027);
  ctx.font=`500 ${Math.round(canvas.width*.015)}px sans-serif`;ctx.fillText(details.kind==="blitz"?"Blitz Wallet":details.kind==="cashu"?(locale==="de"?"Cashu-kompatible Wallet":"Cashu-compatible wallet"):(locale==="de"?"Passende Wallet verwenden":"Use a compatible wallet"),0,canvas.height*.026);ctx.restore();
 }
 const amount=details.amount!==undefined && (details.kind!=="cashu" || details.unit==="sat") ? String(details.amount) : fallbackAmount;
 const expiry=details.expiry || fallbackExpiry;
 if(amount || expiry) {
  ctx.save();ctx.translate(canvas.width*(custom ? .5 : .514),canvas.height*(custom ? .90 : .699));if(!custom)ctx.rotate(Math.PI);ctx.fillStyle="#fff";ctx.fillRect(-canvas.width*.108,-canvas.height*.081,canvas.width*.216,canvas.height*.162);ctx.fillStyle="#17202b";ctx.textAlign="center";ctx.textBaseline="middle";ctx.font=`600 ${Math.round(canvas.width*.020)}px sans-serif`;
  if(amount)ctx.fillText(`${Number(amount).toLocaleString(locale==="de"?"de-DE":"en-US")} ${words[locale].sats}`,0,expiry?-canvas.height*.024:0,canvas.width*.20);
  if(expiry){const [yy,mm,dd]=expiry.split("-");ctx.font=`500 ${Math.round(canvas.width*.014)}px sans-serif`;ctx.fillText(`${words[locale].date}: ${locale==="de"?`${dd}.${mm}.${yy}`:`${yy}-${mm}-${dd}`}`,0,amount?canvas.height*.028:0,canvas.width*.20);}ctx.restore();
 }
}

export default function GiftGenerator({locale="de"}:{locale?:Lang}) {
 const t=words[locale];
 const [selected,setSelected]=useState("bitcoin"),[custom,setCustom]=useState<string|null>(null),[payload,setPayload]=useState(""),[amount,setAmount]=useState(""),[expiry,setExpiry]=useState(""),[index,setIndex]=useState(0),[pos,setPos]=useState<Position>({x:11.05,y:15.2,size:13.5,rotation:45}),[error,setError]=useState(""),[ready,setReady]=useState(false),[busy,setBusy]=useState(false),[isolated,setIsolated]=useState(false);
 const [results,setResults]=useState<{key:string;items:Details[]}|null>(null);
 const canvas=useRef<HTMLCanvasElement>(null);
 const links=useMemo(()=>payload.split(/\r?\n/).map(x=>x.trim()).filter(Boolean),[payload]);
 const duplicate=new Set(links).size!==links.length;
 const amountInvalid=!!amount && (!/^\d+$/.test(amount) || !Number.isSafeInteger(Number(amount)) || Number(amount)<=0);
 const resolved=results?.key===payload ? results.items : null;
 const current=Math.min(index,Math.max(0,links.length-1));
 const imageUrl=selected==="custom" && custom ? custom : templateImage(selected,locale);
 useEffect(()=>{if((window as unknown as {__csGtmLoaded?:boolean}).__csGtmLoaded)window.location.reload();else setIsolated(true);},[]);
 useEffect(()=>()=>{if(custom)URL.revokeObjectURL(custom);},[custom]);
 useEffect(()=>{
  const controller=new AbortController();
  if(links.length>20){setResults(null);return()=>controller.abort();}
  const timer=window.setTimeout(()=>{Promise.all(links.map(link=>giftDetails(link,controller.signal))).then(items=>{if(!controller.signal.aborted)setResults({key:payload,items});});},300);
  return()=>{window.clearTimeout(timer);controller.abort();};
 },[payload,links]);
 useEffect(()=>{
  let cancelled=false;setReady(false);
  if(!isolated || !resolved)return;
  const target=canvas.current;if(!target)return;
  const detail=resolved[current] || {kind:"unknown" as const};
  const scratch=document.createElement("canvas");
  drawVoucher(scratch,imageUrl,selected==="custom",links[current]||"",detail,amount,expiry,pos,locale).then(()=>{if(!cancelled){target.width=scratch.width;target.height=scratch.height;target.getContext("2d")?.drawImage(scratch,0,0);setError("");setReady(true);}}).catch(()=>{if(!cancelled)setError(t.error);});
  return()=>{cancelled=true;};
 },[isolated,resolved,current,imageUrl,selected,links,amount,expiry,pos,locale,t.error]);
 function selectTemplate(id:string){setSelected(id);setPos({x:11.05,y:15.2,size:13.5,rotation:45});}
 function upload(file?:File){if(!file)return;if(!["image/png","image/jpeg","image/webp"].includes(file.type)||file.size>10*1024*1024){setError(t.invalid);return;}setCustom(URL.createObjectURL(file));setSelected("custom");setPos({x:50,y:50,size:25,rotation:0});setError("");}
 async function makePdf(print:boolean){
  if(!ready || !resolved || !links.length || duplicate || amountInvalid || busy)return;
  const popup=print ? window.open("", "_blank") : null;
  if(print && !popup){setError(t.popup);return;}
  if(popup)popup.document.write(`<p>${t.processing}</p>`);
  setBusy(true);setError("");
  try {
   const {jsPDF}=await import("jspdf");const doc=new jsPDF({orientation:"portrait",unit:"mm",format:"a4",compress:true});
   const pageWidth=210,pageHeight=297,margin=10,gap=8,cellHeight=(pageHeight-2*margin-gap)/2,maxVoucherLength=150;
   for(let i=0;i<links.length;i++){
    const scratch=document.createElement("canvas");await drawVoucher(scratch,imageUrl,selected==="custom",links[i],resolved[i],amount,expiry,pos,locale);
    const scale=maxVoucherLength/Math.max(scratch.width,scratch.height),w=scratch.width*scale,h=scratch.height*scale;
    const twoPerPage=scratch.width>=scratch.height && h<=cellHeight;
    if(i>0 && (!twoPerPage || i%2===0))doc.addPage();
    const y=twoPerPage
     ? (links.length===1?(pageHeight-h)/2:margin+(i%2)*(cellHeight+gap)+(cellHeight-h)/2)
     : (pageHeight-h)/2;
    doc.addImage(scratch.toDataURL("image/png"),"PNG",(pageWidth-w)/2,y,w,h,undefined,"FAST");
   }
   if(print && popup){doc.autoPrint();const url=URL.createObjectURL(doc.output("blob"));popup.location.href=url;window.setTimeout(()=>URL.revokeObjectURL(url),300000);}
   else doc.save("bitcoin-gutscheine.pdf");
  }catch{popup?.close();setError(t.error);}finally{setBusy(false);}
 }
 if(!isolated)return null;
 const canExport=ready && !!resolved && links.length>0 && !duplicate && !amountInvalid && !busy;
 return <section className={styles.root}><div className={styles.wrap}><h1>{t.title}</h1><p className={styles.lead}>{t.intro}</p><div className={styles.grid}><div className={styles.controls}>
  <fieldset><legend>{t.choose}</legend><div className={styles.templates}>{templates.map(item=><button type="button" key={item.id} aria-pressed={selected===item.id} onClick={()=>selectTemplate(item.id)}><img src={templateImage(item.id,locale)} alt=""/><span>{item[locale]}</span></button>)}</div><label className={styles.upload}>{t.upload}<input type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>upload(e.target.files?.[0])}/></label><a className={styles.smallLink} href="https://www.canva.com/design/DAGZn0agqO8/N9-dbtrrgX41LK0LKUunSg/view?mode=preview" target="_blank" rel="noopener noreferrer">{t.open} ↗</a></fieldset>
  <label className={styles.field}><span>{t.link}</span><textarea value={payload} onChange={e=>{setPayload(e.target.value);setIndex(0);}} placeholder={t.placeholder} rows={4} spellCheck={false} autoComplete="off"/></label><p className={styles.note}>{t.lines}</p><p className={styles.note}>{t.private}</p>
  {duplicate && <p className={styles.error} role="alert">{t.duplicate}</p>}{links.length>20 && <p className={styles.error} role="alert">{t.limit}</p>}
  {links.length>0 && links.length<=20 && !resolved && <p className={styles.status} role="status">{t.wait}</p>}
  {resolved && links.length>0 && <ol className={styles.giftList}>{resolved.map((detail,i)=><li key={i}><strong>{t.gift} {i+1}</strong><span>{detail.kind==="cashu"?(detail.unit==="sat"?t.cashu:t.unit):detail.kind==="blitz"?(detail.expired?t.expired:detail.fetched?t.blitz:t.lookup):t.unknown}{detail.amount!==undefined && (detail.kind!=="cashu" || detail.unit==="sat")?` · ${detail.amount.toLocaleString(locale==="de"?"de-DE":"en-US")} ${t.sats}`:""}{detail.expiry?` · ${t.date}: ${detail.expiry}`:""}</span></li>)}</ol>}
  <div className={styles.fields}><label className={styles.field}><span>{t.amount}</span><input type="number" min="1" step="1" value={amount} onChange={e=>setAmount(e.target.value)}/></label><label className={styles.field}><span>{t.expiry}</span><input type="date" value={expiry} onChange={e=>setExpiry(e.target.value)}/></label></div>{amountInvalid && <p className={styles.error} role="alert">{t.invalidAmount}</p>}<p className={styles.note}>{t.fallback}</p><p className={styles.note}>{t.expiryHelp}</p>
  <details className={styles.position}><summary>{t.position}</summary>{([[t.horizontal,"x",0,100,.1],[t.vertical,"y",0,100,.1],[t.size,"size",5,50,.5],[t.rotation,"rotation",-180,180,1]] as [string,keyof Position,number,number,number][]).map(([name,key,min,max,step])=><label key={key}><span>{name}: {pos[key]}</span><input type="range" min={min} max={max} step={step} value={pos[key]} onChange={e=>setPos(old=>({...old,[key]:Number(e.target.value)}))}/></label>)}</details>
 </div><div className={styles.preview}><h2>{t.image}</h2>{links.length>1 && <label className={styles.field}><span>{t.select}</span><select value={current} onChange={e=>setIndex(Number(e.target.value))}>{links.map((_,i)=><option value={i} key={i}>{t.gift} {i+1}</option>)}</select></label>}<canvas ref={canvas} aria-label={t.image}/>{!links.length && <p className={styles.note}>{t.preview}</p>}{error && <p className={styles.error} role="alert">{error}</p>}<button className={styles.primary} type="button" disabled={!canExport} onClick={()=>makePdf(false)}>{busy?t.processing:t.download}</button><button className={styles.secondary} type="button" disabled={!canExport} onClick={()=>makePdf(true)}>{t.print}</button><p className={styles.note}>{t.sheet}</p><p className={styles.note}>{t.pdfHint}</p><p className={styles.note}>{t.scan}</p></div></div></div></section>;
}
