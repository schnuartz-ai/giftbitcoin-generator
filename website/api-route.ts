import { NextResponse } from "next/server";
// Only the non-secret gift UUID is sent to Blitz. Never accept or log the claim secret.
export async function POST(request:Request) {
 try {
  if(Number(request.headers.get("content-length") || 0)>1024)return new NextResponse(null,{status:413});
  const body=await request.json(); const id=body?.id;
  if(typeof id!=="string" || !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id) || Object.keys(body).length!==1)return new NextResponse(null,{status:400});
  const res=await fetch("https://blitzwalletapp.com/getBitcoinGiftDetails",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({giftUUID:id}),cache:"no-store",signal:AbortSignal.timeout(6000)});
  if(!res.ok)return new NextResponse(null,{status:502});
  const result=await res.json(); const d=result?.data;
  if(result?.status!=="SUCCESS" || !d || typeof d!=="object")return new NextResponse(null,{status:404});
  return NextResponse.json({amount:typeof d.amount==="number"?d.amount:null, denomination:typeof d.denomination==="string"?d.denomination:null,expireTime:typeof d.expireTime==="number"?d.expireTime:null},{headers:{"Cache-Control":"no-store"}});
 } catch {return new NextResponse(null,{status:502,headers:{"Cache-Control":"no-store"}});}
}
