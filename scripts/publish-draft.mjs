/**
 * Thay dữ liệu hiện tại bằng toàn bộ mục trích xuất từ các PDF có mặt trong materials/.
 * Các trường bị PDF tách hỏng được để rỗng và có nhãn needs-review — không bịa.
 * Giữ ID cho mục đã công bố để bảo toàn lịch sử người học.
 * Có thể chạy lại không nhân đôi dữ liệu; không đụng PDF nguồn.
 */
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(import.meta.dirname,'..');
const source=process.argv[2] || path.join(root,'.generated/catalog-draft.json');
if(!fs.existsSync(source))throw Error(`Không tìm thấy bản trích xuất ${source}`);
const draft=JSON.parse(fs.readFileSync(source,'utf8'));
if(!Array.isArray(draft.items)||!Array.isArray(draft.sources))throw Error('Sai định dạng catalog-draft.json');
const definitions={
 vocabulary:{key:'word',prefix:'v',fields:['word','reading','meaning','example']},
 kanji:{key:'char',prefix:'k',fields:['char','hanviet','on','kun','meaning','example']},
 grammar:{key:'pattern',prefix:'g',fields:['pattern','meaning','usage','example','translation']}
};
const clean=s=>String(s??'').normalize('NFKC').replace(/\s+/g,'').replace(/[〜～]/g,'~').toLowerCase();
const sourceId=(source)=>/HKI\s*([0-9]+)/i.exec(source?.document||'')?.[1] || 'x';
const results={};
for(const [type,def] of Object.entries(definitions)){
 const file=path.join(root,'data',type+'.json');
 const original=JSON.parse(fs.readFileSync(file,'utf8'));
 let counter=Math.max(0,...original.map(x=>Number(String(x.id).replace(/\D/g,''))||0));
 const usedIds=new Set(),output=[];
 for(const item of draft.items.filter(x=>x.type===type && !!x[def.key])){
   const key=clean(item[def.key]);
   // Prefer a published ID from the same PDF volume. For pre-existing items with no source, match exact headword.
   const old=original.find(x=>!usedIds.has(x.id) && clean(x[def.key])===key && (!x.source || sourceId(x.source)===sourceId(item.source)));
   const id=old?.id||`${def.prefix}${String(++counter).padStart(3,'0')}`;
   usedIds.add(id);
   const result={id};
   for(const f of def.fields){
     // Preserve previously completed/edited fields when they exist; source extraction can contain broken furigana.
     result[f]=(old?.[f]&&old[f].trim())?old[f]:String(item[f]??'').trim();
   }
   result.lesson=item.lesson??null;
   result.volume=Number(sourceId(item.source))||null;
   result.source=item.source;
   result.reviewed=old?.reviewed===true;
   result.issues=[...(item.issues||[])];
   for(const f of def.fields){if(!result[f]&&!result.issues.includes(f+'_missing'))result.issues.push(f+'_missing');}
   if(type==='grammar'&&old?.exercise)result.exercise=old.exercise;
   output.push(result);
 }
 // Items learned in previous releases without a matching PDF candidate still remain reachable by original IDs.
 for(const old of original){if(!usedIds.has(old.id)){output.push({...old,legacy:true});usedIds.add(old.id);}}
 fs.writeFileSync(file,JSON.stringify(output,null,2)+'\n','utf8');
 results[type]={count:output.length,importedCandidates:draft.items.filter(x=>x.type===type).length,reviewNeeded:output.filter(x=>x.reviewed!==true).length};
}
const manifest={program:'Japanese for Tien — JLPT N2',status:'published-from-pdf-extraction-with-review-flags',sources:draft.sources.map(x=>({...x,status:'published-as-extracted-needs-review'})),counts:results,note:'Đã đưa các mục trích xuất vào phần học theo yêu cầu của chủ tài liệu. Trường trống không được đoán; một số cách đọc/nghĩa có thể cần đối chiếu PDF. Các PDF không được phân tích có thể còn thiếu.'};
fs.writeFileSync(path.join(root,'data/manifest.json'),JSON.stringify(manifest,null,2)+'\n');
console.log(JSON.stringify(manifest,null,2));
