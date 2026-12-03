"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import QRCode from "qrcode";
import { inspectGift } from "./gift-data";
import styles from "./gift.module.css";

type Lang = "de" | "en";
type Details = { amount?: number; expiry?: string; kind: "cashu" | "blitz" | "unknown"; unit?: string };
type QrPlacement = { x: number; y: number; size: number; rotation: number };
const templates = [{id:"bitcoin",de:"Bitcoin",en:"Bitcoin"},{id:"geburtstag",de:"Geburtstag",en:"Birthday"},{id:"weihnachten",de:"Weihnachten",en:"Christmas"}] as const;
const words = {
 de: {title:"Bitcoin-Gutschein schön gestalten",intro:"Wähle ein Motiv, füge einen oder mehrere Geschenklinks ein und erstelle ein druckfertiges PDF.",choose:"1. Vorlage auswählen",upload:"Eigenes Bild hochladen",link:"2. Geschenklinks oder Cashu-Tokens",placeholder:"Einen Link oder Token pro Zeile einfügen",private:"QR-Codes und PDF werden vollständig in deinem Browser erstellt. Weder Geschenk-ID noch Link werden an ClavaStack oder Blitz gesendet. Betrag und Ablauf trägst du bei Bedarf selbst ein. Wer einen QR-Code sieht, kann das Geschenk einlösen.",amount:"Gemeinsamer Betrag in Sats (optional)",expiry:"Gemeinsames Ablaufdatum (optional)",fallback:"Diese Angaben gelten für alle Gutscheine. Automatisch gelesen wird nur der Cashu-Betrag aus dem Token; Betrag und Ablauf bei Blitz trägst du hier ein. Eingetragene Werte haben Vorrang.",expiryHelp:"Bei Blitz findest du die Frist in der App und trägst sie hier manuell ein. Ein gewöhnlicher Cashu-Token enthält kein allgemeines Ablaufdatum.",image:"Gutscheinvorschau",printPreview:"DIN-A4-Druckbild",download:"Druck-PDF herunterladen",print:"PDF öffnen und drucken",size:"Gutscheingröße (lange Kante)",sizeHint:"Reglerbereich: 15 cm bis {max} cm. Bei 15 cm ist die lange Kante gefaltet etwa 10 cm. Die Maximalgröße richtet sich nach dem A4-Druckbereich.",safeMargins:"Sicherheitsrand: 25,4 mm rundum; konservativ an einem 1-Zoll-Seitenrand orientiert.",error:"Das PDF konnte nicht erstellt werden. Prüfe die Links und versuche es erneut.",invalid:"Bitte lade ein PNG-, JPEG- oder WebP-Bild bis 10 MB hoch.",open:"Vorlage in Canva bearbeiten",scan:"Prüfe jeden QR-Code mit der passenden Wallet, bevor du die Gutscheine verschenkst. Cashu benötigt eine Cashu-kompatible Wallet; Blitz-Geschenke werden in Blitz eingelöst.",date:"Einlösen bis",validUntil:"Gültig bis",sats:"Sats",lines:"Ein Link pro Zeile. Alle Gutscheine verwenden dieselbe Vorlage.",sheet:"Die Vorschau zeigt den Gutschein. Im PDF werden mehrere Gutscheine pro Seite angeordnet, wenn sie mit dieser Größe in den Druckbereich passen; weitere beginnen auf einer neuen Seite.",duplicate:"Derselbe Link steht mehrfach in der Liste. Verwende für jedes Geschenk einen eigenen Link: Ein Geschenk kann nur einmal eingelöst werden.",limit:"Bitte höchstens 20 Links gleichzeitig eingeben.",payloadLimit:"Der eingegebene Text ist zu lang. Bitte höchstens 50.000 Zeichen eingeben.",select:"Gutschein in der Vorschau",gift:"Gutschein",unknown:"Betrag und Ablauf nicht erkannt",cashu:"Cashu-Betrag aus Token; Einlösbarkeit nicht geprüft",blitz:"Blitz-Geschenk",blitzNote:"Blitz-Betrag und Ablauf werden nicht abgerufen. Trage sie oben ein, wenn du sie kennst.",unit:"Einheit ist nicht Sats",popup:"Das Browserfenster wurde blockiert. Bitte Pop-ups erlauben oder das PDF herunterladen und drucken.",processing:"PDF wird erstellt …",invalidAmount:"Bitte einen positiven ganzzahligen Betrag in Sats eingeben.",pdfHint:"A4 bei tatsächlicher Größe/100 % drucken. Lange Kante: {long} cm; gefaltet etwa {folded} cm.",messageMode:"Persönlichen Text eintragen",detailsMode:"Betrag und Ablauf im Feld anzeigen",messageLabel:"Persönlicher Text auf dem Gutschein (optional)",messagePlaceholder:"Zum Beispiel: Für deinen ersten Bitcoin-Schritt!",messageHint:"Dein persönlicher Text ersetzt die Wallet-Anleitung auf dem Gutschein."},
 en: {title:"Design your Bitcoin gift",intro:"Choose a design, add one or more gift links, and create a print-ready PDF.",choose:"1. Choose a template",upload:"Upload your own image",link:"2. Gift links or Cashu tokens",placeholder:"Paste one link or token per line",private:"QR codes and PDF are created entirely in your browser. Neither the gift ID nor the link is sent to ClavaStack or Blitz. Enter amount and expiry yourself if needed. Anyone who sees a QR code can redeem the gift.",amount:"Shared amount in sats (optional)",expiry:"Shared expiry date (optional)",fallback:"These values apply to all vouchers. Only the Cashu amount is read automatically from the token; enter Blitz amounts and expiry dates here. Values you enter take precedence.",expiryHelp:"Find the expiry time in Blitz and enter it here manually. An ordinary Cashu token has no general expiry date.",image:"Voucher preview",printPreview:"A4 print layout",download:"Download print PDF",print:"Open and print PDF",size:"Voucher size (long edge)",sizeHint:"Slider range: 15 cm to {max} cm. At 15 cm, the long edge folds to about 10 cm. The maximum is based on the A4 printable area.",safeMargins:"Safety margin: 25.4 mm on each side, using a conservative 1-inch page margin.",error:"The PDF could not be created. Check the links and try again.",invalid:"Please upload a PNG, JPEG or WebP image up to 10 MB.",open:"Edit template in Canva",scan:"Test each QR code with the appropriate wallet before gifting. Cashu requires a compatible wallet; Blitz gifts are redeemed in Blitz.",date:"Redeem by",validUntil:"Valid until",sats:"sats",lines:"One link per line. All vouchers use the same template.",sheet:"The preview shows the voucher. The PDF arranges multiple vouchers on each page when they fit in the print area; any remaining vouchers start on a new page.",duplicate:"The same link appears more than once. Use a different link for each gift: a gift can only be redeemed once.",limit:"Please enter at most 20 links at a time.",payloadLimit:"The pasted text is too long. Please enter at most 50,000 characters.",select:"Voucher to preview",gift:"Voucher",unknown:"Amount and expiry not detected",cashu:"Cashu amount read from token; redeemability not checked",blitz:"Blitz gift",blitzNote:"Blitz amounts and expiry are not retrieved. Enter them above if you know them.",unit:"Unit is not sats",popup:"The browser blocked the new window. Allow pop-ups, or download and print the PDF.",processing:"Creating PDF …",invalidAmount:"Enter a positive whole number of sats.",pdfHint:"Print A4 at actual size (100%). Long edge: {long} cm; folded, about {folded} cm.",messageMode:"Add a personal message",detailsMode:"Show amount and expiry in the box",messageLabel:"Personal message on the voucher (optional)",messagePlaceholder:"For example: Enjoy your first Bitcoin!",messageHint:"Your personal message replaces the wallet instructions on the voucher."}
};
const ASSET = "/giftbitcoin-generator/";
const templateImage=(id:string,locale:Lang)=>`${ASSET}${locale==="en"?"en/":""}${id}.png`;
const A4 = { width: 210, height: 297, margin: 25.4, gap: 8 };
const MIN_VOUCHER_LENGTH_MM = 150;
const MAX_PAYLOAD_CHARS = 50000;
const DEFAULT_ARTWORK_SIZE = { width: 1999, height: 1422 };
const TEMPLATE_QR_PLACEMENT: QrPlacement = { x: 11.05, y: 15.2, size: 13.5, rotation: 45 };
const CUSTOM_QR_PLACEMENT: QrPlacement = { x: 50, y: 50, size: 25, rotation: 0 };

function maxVoucherLengthMm(width: number, height: number) {
 const areaWidth=A4.width-2*A4.margin,areaHeight=A4.height-2*A4.margin;
 if(!width || !height) return MIN_VOUCHER_LENGTH_MM;
 const normalScale=Math.min(areaWidth/width,areaHeight/height);
 const rotatedScale=Math.min(areaWidth/height,areaHeight/width);
 return Math.max(MIN_VOUCHER_LENGTH_MM,Math.floor(Math.max(normalScale,rotatedScale)*Math.max(width,height)));
}

function fitVoucher(width: number, height: number, longEdgeMm: number) {
 const areaWidth=A4.width-2*A4.margin,areaHeight=A4.height-2*A4.margin;
 const scale=longEdgeMm/Math.max(width,height);
 let fittedWidth=width*scale,fittedHeight=height*scale,rotated=false;
 const fits=(w:number,h:number)=>w<=areaWidth+0.01 && h<=areaHeight+0.01;
 if(!fits(fittedWidth,fittedHeight) && fits(fittedHeight,fittedWidth)) {
  [fittedWidth,fittedHeight]=[fittedHeight,fittedWidth];
  rotated=true;
 }
 return {width:fittedWidth,height:fittedHeight,rotated};
}

function rotateCanvas90(source: HTMLCanvasElement) {
 const rotated=document.createElement("canvas");
 rotated.width=source.height;rotated.height=source.width;
 const ctx=rotated.getContext("2d");
 if(!ctx) throw new Error("no canvas");
 ctx.translate(rotated.width/2,rotated.height/2);ctx.rotate(Math.PI/2);
 ctx.drawImage(source,-source.width/2,-source.height/2);
 return rotated;
}

function wrapText(ctx: CanvasRenderingContext2D, text: string, maxWidth: number) {
 const lines: string[]=[];
 for(const paragraph of text.split(/\r?\n/)) {
  let line="";
  for(const word of paragraph.split(/\s+/).filter(Boolean)) {
   const candidate=line?`${line} ${word}`:word;
   if(line && ctx.measureText(candidate).width>maxWidth) {lines.push(line);line=word;} else line=candidate;
  }
  lines.push(line);
 }
 return lines;
}

function drawMessage(ctx: CanvasRenderingContext2D, canvas: HTMLCanvasElement, text: string, custom: boolean, panel: "writing" | "wallet" = "writing") {
 if(!text.trim()) return;
 const centerX=canvas.width*(panel==="wallet" ? .813 : custom ? .5 : .514);
 const centerY=canvas.height*(panel==="wallet" ? .699 : custom ? .9 : .699);
 const boxWidth=canvas.width*(panel==="wallet" ? .316 : custom ? .72 : .216);
 const boxHeight=canvas.height*(panel==="wallet" ? .198 : custom ? .19 : .162);
 ctx.save();
 ctx.translate(centerX,centerY);
 if(panel==="wallet" || (!custom && panel==="writing")) ctx.rotate(Math.PI);
 ctx.fillStyle="#fff";
 ctx.fillRect(-boxWidth/2,-boxHeight/2,boxWidth,boxHeight);
 const maxWidth=boxWidth*.88,maxHeight=boxHeight*.78;
 let fontSize=canvas.width*(panel==="wallet" ? .019 : custom ? .026 : .015);
 let lines:string[]=[];
 do {
  ctx.font="500 "+Math.round(fontSize)+"px sans-serif";
  lines=wrapText(ctx,text,maxWidth);
  if(lines.length*fontSize*1.25<=maxHeight) break;
  fontSize-=canvas.width*.001;
 } while(fontSize>canvas.width*.009);
 ctx.fillStyle="#17202b";ctx.textAlign="center";ctx.textBaseline="middle";
 const lineHeight=fontSize*1.25,startY=-(lines.length-1)*lineHeight/2;
 lines.forEach((line,index)=>ctx.fillText(line,0,startY+index*lineHeight,maxWidth));
 ctx.restore();
}

async function drawVoucher(canvas: HTMLCanvasElement, imageUrl: string, custom: boolean, link: string, details: Details, fallbackAmount: string, fallbackExpiry: string, message: string, messageMode: boolean, qrPlacement: QrPlacement, locale: Lang) {
 const bg=new Image();
 bg.src=imageUrl;
 await bg.decode();
 if(bg.naturalWidth*bg.naturalHeight>32000000) throw new Error("image too large");
 canvas.width=bg.naturalWidth;
 canvas.height=bg.naturalHeight;
 const ctx=canvas.getContext("2d");
 if(!ctx) throw new Error("no canvas");
 ctx.drawImage(bg,0,0);
 if(link) {
  const qr=document.createElement("canvas");
  await QRCode.toCanvas(qr,link,{errorCorrectionLevel:"M",margin:4,width:1024});
  const qsize=canvas.width*qrPlacement.size/100;
  ctx.save();
  ctx.translate(canvas.width*qrPlacement.x/100,canvas.height*qrPlacement.y/100);
  ctx.rotate(qrPlacement.rotation*Math.PI/180);
  ctx.imageSmoothingEnabled=false;
  ctx.drawImage(qr,-qsize/2,-qsize/2,qsize,qsize);
  ctx.restore();
 }
 if(!custom) {
  if(messageMode && message.trim()) drawMessage(ctx,canvas,message,false,"wallet");
  else {
   ctx.save();
   ctx.translate(canvas.width*.813,canvas.height*.699);
   ctx.rotate(Math.PI);
   ctx.fillStyle="#fff";
   ctx.fillRect(-canvas.width*.158,-canvas.height*.099,canvas.width*.316,canvas.height*.198);
   ctx.fillStyle="#17202b";
   ctx.textAlign="center";
   ctx.textBaseline="middle";
   ctx.font="600 "+Math.round(canvas.width*.018)+"px sans-serif";
   ctx.fillText(locale==="de"?"Gutschein einlösen":"Redeem your gift",0,-canvas.height*.027);
   ctx.font="500 "+Math.round(canvas.width*.015)+"px sans-serif";
   ctx.fillText(details.kind==="blitz"?"Blitz Wallet":details.kind==="cashu"?(locale==="de"?"Cashu-kompatible Wallet":"Cashu-compatible wallet"):(locale==="de"?"Passende Wallet verwenden":"Use a compatible wallet"),0,canvas.height*.026);
   ctx.restore();
  }
 }
 const amount=details.amount!==undefined && (details.kind!=="cashu" || details.unit==="sat") ? String(details.amount) : fallbackAmount;
 const expiry=details.expiry || fallbackExpiry;
 const formattedAmount=amount?Number(amount).toLocaleString(locale==="de"?"de-DE":"en-US")+" "+words[locale].sats:"";
 const formattedExpiry=expiry?(()=>{
  const [yy,mm,dd]=expiry.split("-");
  return (messageMode?words[locale].validUntil:words[locale].date)+": "+(locale==="de"?dd+"."+mm+"."+yy:yy+"-"+mm+"-"+dd);
 })():"";
 if(messageMode && (formattedAmount || formattedExpiry)) {
  const label=[formattedAmount,formattedExpiry].filter(Boolean).join("  ·  ");
  ctx.save();
  ctx.textAlign="center";
  ctx.textBaseline="middle";
  let fontSize=canvas.width*(custom ? .021 : .026);
  const maxWidth=canvas.width*(custom ? .70 : .58);
  if(custom) {
   ctx.fillStyle="rgba(255,255,255,.92)";
   ctx.fillRect(canvas.width*.15,canvas.height*.72,canvas.width*.70,canvas.height*.08);
   ctx.fillStyle="#17202b";
  } else ctx.fillStyle=selectedForInk(imageUrl)?"#fff":"#7f1d1d";
  do {
   ctx.font="700 "+Math.round(fontSize)+"px sans-serif";
   if(ctx.measureText(label).width<=maxWidth) break;
   fontSize-=canvas.width*.001;
  } while(fontSize>canvas.width*.012);
  ctx.fillText(label,custom?canvas.width*.5:canvas.width*.71,custom?canvas.height*.76:canvas.height*.039,maxWidth);
  ctx.restore();
 }
 if(messageMode) {
  if(custom) drawMessage(ctx,canvas,message,true);
 } else if(amount || expiry) {
  ctx.save();
  ctx.translate(canvas.width*(custom ? .5 : .514),canvas.height*(custom ? .90 : .699));
  if(!custom) ctx.rotate(Math.PI);
  ctx.fillStyle="#fff";
  ctx.fillRect(-canvas.width*.108,-canvas.height*.081,canvas.width*.216,canvas.height*.162);
  ctx.fillStyle="#17202b";
  ctx.textAlign="center";
  ctx.textBaseline="middle";
  ctx.font="600 "+Math.round(canvas.width*.020)+"px sans-serif";
  if(formattedAmount) ctx.fillText(formattedAmount,0,expiry?-canvas.height*.024:0,canvas.width*.20);
  if(formattedExpiry) {
   ctx.font="500 "+Math.round(canvas.width*.014)+"px sans-serif";
   ctx.fillText(formattedExpiry,0,amount?canvas.height*.028:0,canvas.width*.20);
  }
  ctx.restore();
 }
}

function selectedForInk(imageUrl:string) { return imageUrl.includes("weihnachten"); }

export default function GiftGenerator({locale="de"}:{locale?:Lang}) {
 const t=words[locale];
 const [selected,setSelected]=useState("bitcoin"),[custom,setCustom]=useState<string|null>(null),[payload,setPayload]=useState(""),[amount,setAmount]=useState(""),[expiry,setExpiry]=useState(""),[message,setMessage]=useState(""),[messageMode,setMessageMode]=useState(true),[index,setIndex]=useState(0),[voucherLengthMm,setVoucherLengthMm]=useState(MIN_VOUCHER_LENGTH_MM),[error,setError]=useState(""),[ready,setReady]=useState(false),[busy,setBusy]=useState(false),[isolated,setIsolated]=useState(false);
 const [results,setResults]=useState<{key:string;items:Details[]}|null>(null);
  const [showPrintLayout,setShowPrintLayout]=useState(false);
  const [artDimensions,setArtDimensions]=useState(DEFAULT_ARTWORK_SIZE);
 const canvas=useRef<HTMLCanvasElement>(null);
 const links=useMemo(()=>payload.split(/\r?\n/).map(x=>x.trim()).filter(Boolean),[payload]);
 const duplicate=new Set(links).size!==links.length;
 const payloadTooLong=payload.length>MAX_PAYLOAD_CHARS;
 const amountInvalid=!!amount && (!/^\d+$/.test(amount) || !Number.isSafeInteger(Number(amount)) || Number(amount)<=0);
 const resolved=results?.key===payload ? results.items : null;
 const current=Math.min(index,Math.max(0,links.length-1));
 const imageUrl=selected==="custom" && custom ? custom : templateImage(selected,locale);
 const qrPlacement=selected==="custom"?CUSTOM_QR_PLACEMENT:TEMPLATE_QR_PLACEMENT;
  useEffect(()=>{let active=true;const image=new Image();image.onload=()=>{if(active)setArtDimensions({width:image.naturalWidth,height:image.naturalHeight});};image.src=imageUrl;return()=>{active=false;image.onload=null;};},[imageUrl]);
  const maxLength=maxVoucherLengthMm(artDimensions.width,artDimensions.height);
  const printLengthMm=Math.min(voucherLengthMm,maxLength);
  const pageLayout=fitVoucher(artDimensions.width,artDimensions.height,printLengthMm);
  const numberLocale=locale==="de"?"de-DE":"en-US";
  const longEdgeCm=(printLengthMm/10).toLocaleString(numberLocale,{minimumFractionDigits:1,maximumFractionDigits:1});
  const foldedLengthCm=(printLengthMm/15).toLocaleString(numberLocale,{minimumFractionDigits:1,maximumFractionDigits:1});
  const maxEdgeCm=(maxLength/10).toLocaleString(numberLocale,{minimumFractionDigits:1,maximumFractionDigits:1});
  const sizeHint=t.sizeHint.replace("{max}",maxEdgeCm);
  const printHint=t.pdfHint.replace("{long}",longEdgeCm).replace("{folded}",foldedLengthCm);
 useEffect(()=>{if((window as unknown as {__csGtmLoaded?:boolean}).__csGtmLoaded)window.location.reload();else setIsolated(true);},[]);
 useEffect(()=>()=>{if(custom)URL.revokeObjectURL(custom);},[custom]);
 useEffect(()=>{
  if(links.length>20){setResults(null);return;}
  setResults({key:payload,items:links.map(link=>inspectGift(link))});
 },[payload,links]);
  useEffect(()=>{
  let cancelled=false;setReady(false);
   if(!isolated)return;
  const target=canvas.current;if(!target)return;
   const detail=resolved?.[current] || {kind:"unknown" as const};
  const scratch=document.createElement("canvas");
   drawVoucher(scratch,imageUrl,selected==="custom",links[current]||"",detail,amount,expiry,message,messageMode,qrPlacement,locale).then(()=>{if(!cancelled){target.width=scratch.width;target.height=scratch.height;target.getContext("2d")?.drawImage(scratch,0,0);setError("");setReady(true);}}).catch(()=>{if(!cancelled)setError(t.error);});
  return()=>{cancelled=true;};
  },[isolated,resolved,current,imageUrl,selected,links,amount,expiry,message,messageMode,qrPlacement,locale,t.error]);
  function selectTemplate(id:string){setSelected(id);}
  function upload(file?:File){if(!file)return;if(!["image/png","image/jpeg","image/webp"].includes(file.type)||file.size>10*1024*1024){setError(t.invalid);return;}setCustom(URL.createObjectURL(file));setSelected("custom");setError("");}
 async function makePdf(print:boolean){
  if(!ready || !resolved || !links.length || duplicate || amountInvalid || payloadTooLong || busy)return;
  const popup=print ? window.open("", "_blank") : null;
  if(print && !popup){setError(t.popup);return;}
  if(popup){const note=popup.document.createElement("p");note.textContent=t.processing;(popup.document.body || popup.document.documentElement).appendChild(note);}
  setBusy(true);setError("");
  try {
   const {jsPDF}=await import("jspdf");const doc=new jsPDF({orientation:"portrait",unit:"mm",format:"a4",compress:true});
    const pageWidth=A4.width,pageHeight=A4.height,margin=A4.margin,gap=A4.gap,areaWidth=pageWidth-2*margin,areaHeight=pageHeight-2*margin;
   for(let i=0;i<links.length;i++){
     const scratch=document.createElement("canvas");await drawVoucher(scratch,imageUrl,selected==="custom",links[i],resolved[i],amount,expiry,message,messageMode,qrPlacement,locale);
      const layout=fitVoucher(scratch.width,scratch.height,printLengthMm);
      const output=layout.rotated?rotateCanvas90(scratch):scratch;
      const w=layout.width,h=layout.height;
      const verticalPair=w<=areaWidth && 2*h+gap<=areaHeight;
      const horizontalPair=h<=areaHeight && 2*w+gap<=areaWidth;
      const axis=verticalPair?"vertical":horizontalPair?"horizontal":null;
      const perPage=axis?2:1,slot=i%perPage;
      if(i>0 && slot===0)doc.addPage();
      const itemsOnPage=Math.min(perPage,links.length-Math.floor(i/perPage)*perPage);
      let x=(pageWidth-w)/2,y=(pageHeight-h)/2;
      if(itemsOnPage>1 && axis==="vertical") {
       const cellHeight=(areaHeight-gap)/2;
       y=margin+slot*(cellHeight+gap)+(cellHeight-h)/2;
      } else if(itemsOnPage>1 && axis==="horizontal") {
       const cellWidth=(areaWidth-gap)/2;
       x=margin+slot*(cellWidth+gap)+(cellWidth-w)/2;
      }
      doc.addImage(output.toDataURL("image/png"),"PNG",x,y,w,h,undefined,"FAST");
   }
   if(print && popup){doc.autoPrint();const url=URL.createObjectURL(doc.output("blob"));popup.location.href=url;window.setTimeout(()=>URL.revokeObjectURL(url),300000);}
   else doc.save("bitcoin-gutscheine.pdf");
  }catch{popup?.close();setError(t.error);}finally{setBusy(false);}
 }
 if(!isolated)return null;
 const canExport=ready && !!resolved && links.length>0 && !duplicate && !amountInvalid && !payloadTooLong && !busy;
 return <section className={styles.root}><div className={styles.wrap}><h1>{t.title}</h1><p className={styles.lead}>{t.intro}</p><div className={styles.grid}><div className={styles.controls}>
 <fieldset><legend>{t.choose}</legend><div className={styles.templates}>{templates.map(item=><button type="button" key={item.id} aria-pressed={selected===item.id} onClick={()=>selectTemplate(item.id)}><img src={templateImage(item.id,locale)} alt=""/><span>{item[locale]}</span></button>)}</div><label className={styles.upload}>{t.upload}<input type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>upload(e.target.files?.[0])}/></label><a className={styles.smallLink} href="https://www.canva.com/design/DAGZn0agqO8/N9-dbtrrgX41LK0LKUunSg/view?mode=preview" target="_blank" rel="noopener noreferrer">{t.open} ↗</a></fieldset>
  <label className={styles.field}><span>{t.link}</span><textarea value={payload} onChange={e=>{setPayload(e.target.value);setIndex(0);}} placeholder={t.placeholder} rows={4} spellCheck={false} autoComplete="off" autoCorrect="off" autoCapitalize="none" maxLength={MAX_PAYLOAD_CHARS}/></label><p className={styles.note}>{t.lines}</p><p className={styles.note}>{t.private}</p>
  {duplicate && <p className={styles.error} role="alert">{t.duplicate}</p>}{links.length>20 && <p className={styles.error} role="alert">{t.limit}</p>}{payloadTooLong && <p className={styles.error} role="alert">{t.payloadLimit}</p>}
  {resolved && links.length>0 && <ol className={styles.giftList}>{resolved.map((detail,i)=><li key={i}><strong>{t.gift} {i+1}</strong><span>{detail.kind==="cashu"?(detail.unit==="sat"?t.cashu:t.unit):detail.kind==="blitz"?t.blitz:t.unknown}{detail.amount!==undefined && detail.kind==="cashu" && detail.unit==="sat"?` · ${detail.amount.toLocaleString(locale==="de"?"de-DE":"en-US")} ${t.sats}`:""}{detail.expiry?` · ${t.date}: ${detail.expiry}`:""}</span></li>)}</ol>}{resolved?.some(detail=>detail.kind==="blitz") && <p className={styles.note}>{t.blitzNote}</p>}
  <div className={styles.fields}><label className={styles.field}><span>{t.amount}</span><input type="number" min="1" step="1" value={amount} onChange={e=>setAmount(e.target.value)} autoComplete="off" autoCorrect="off" autoCapitalize="none" spellCheck={false}/></label><label className={styles.field}><span>{t.expiry}</span><input type="date" value={expiry} onChange={e=>setExpiry(e.target.value)} autoComplete="off"/></label></div><label className={styles.modeSwitch}><input type="checkbox" checked={messageMode} onChange={e=>setMessageMode(e.target.checked)}/><span className={styles.switchTrack} aria-hidden="true"/><span>{messageMode?t.messageMode:t.detailsMode}</span></label>{messageMode && <><label className={styles.field}><span>{t.messageLabel}</span><textarea value={message} onChange={e=>setMessage(e.target.value)} placeholder={t.messagePlaceholder} rows={3} maxLength={240} spellCheck={false} autoComplete="off" autoCorrect="off" autoCapitalize="none"/></label><p className={styles.note}>{t.messageHint}</p></>}{amountInvalid && <p className={styles.error} role="alert">{t.invalidAmount}</p>}<p className={styles.note}>{t.fallback}</p><p className={styles.note}>{t.expiryHelp}</p>
    <label className={styles.field}><span>{t.size}: {longEdgeCm} cm</span><input className={styles.sizeSlider} type="range" min={MIN_VOUCHER_LENGTH_MM} max={maxLength} step={1} value={printLengthMm} onChange={e=>setVoucherLengthMm(Number(e.target.value))} onPointerDown={()=>setShowPrintLayout(true)} onPointerUp={()=>setShowPrintLayout(false)} onPointerCancel={()=>setShowPrintLayout(false)} onLostPointerCapture={()=>setShowPrintLayout(false)} onBlur={()=>setShowPrintLayout(false)} onKeyDown={e=>{if(e.key.startsWith("Arrow")||["PageUp","PageDown","Home","End"].includes(e.key))setShowPrintLayout(true)}} onKeyUp={()=>setShowPrintLayout(false)}/></label><p className={styles.note}>{sizeHint}</p><p className={styles.note}>{t.safeMargins}</p>
   </div><div className={styles.preview}><h2>{showPrintLayout?t.printPreview:t.image}</h2>{links.length>1 && <label className={styles.field}><span>{t.select}</span><select value={current} onChange={e=>setIndex(Number(e.target.value))}>{links.map((_,i)=><option value={i} key={i}>{t.gift} {i+1}</option>)}</select></label>}<div className={showPrintLayout?styles.pagePreview:undefined} aria-label={showPrintLayout?t.printPreview:t.image}>{showPrintLayout && <div className={styles.safeArea} aria-hidden="true"/>}<canvas ref={canvas} aria-label={t.image} style={showPrintLayout?{width:`${(pageLayout.rotated?pageLayout.height:pageLayout.width)/A4.width*100}%`,height:`${(pageLayout.rotated?pageLayout.width:pageLayout.height)/A4.height*100}%`,transform:pageLayout.rotated?"translate(-50%,-50%) rotate(90deg)":"translate(-50%,-50%)"}:undefined}/></div>{error && <p className={styles.error} role="alert">{error}</p>}<button className={styles.primary} type="button" disabled={!canExport} onClick={()=>makePdf(false)}>{busy?t.processing:t.download}</button><button className={styles.secondary} type="button" disabled={!canExport} onClick={()=>makePdf(true)}>{t.print}</button><p className={styles.note}>{t.sheet}</p><p className={styles.note}>{printHint}</p><p className={styles.note}>{t.scan}</p></div></div></div></section>;
}
