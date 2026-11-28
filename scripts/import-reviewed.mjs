/**
 * Chỉ nhập dữ liệu JSON do người hoặc AI đã rà soát từng mục từ PDF.
 * Chạy thử: node scripts/import-reviewed.mjs --type kanji --input review.json
 * Ghi thật: ... --apply
 * Định dạng đầu vào: mảng { ...fullFields, reviewed:true, source:{document,page} }.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const argv = process.argv.slice(2);
const opt = (name) => {const i=argv.indexOf(name);return i>=0?argv[i+1]:undefined;};
const kind=opt("--type"), input=opt("--input"), apply=argv.includes("--apply");
const kinds=["vocabulary","kanji","grammar"];
if(!kinds.includes(kind)||!input){console.error("Cách dùng: node scripts/import-reviewed.mjs --type <vocabulary|kanji|grammar> --input <reviewed.json> [--apply]");process.exit(1);}
const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),"..");
const inputFile=path.resolve(input), outFile=path.join(base,"data",`${kind}.json`);
const rows=JSON.parse(fs.readFileSync(inputFile,"utf8"));
if(!Array.isArray(rows)||!rows.length){console.error("File nhập phải là mảng không rỗng");process.exit(1);}
const fields={vocabulary:["word","reading","meaning","example"],kanji:["char","hanviet","on","kun","meaning","example"],grammar:["pattern","meaning","usage","example","translation"]}[kind];
for(const [i,row]of rows.entries()){
 if(row.reviewed!==true)throw Error(`Mục ${i+1} chưa xác nhận reviewed:true`);
 for(const f of fields)if(typeof row[f]!=="string"||!row[f].trim())throw Error(`Mục ${i+1} thiếu ${f}`);
 if(typeof row.id!=="string"||!row.id)throw Error(`Mục ${i+1} thiếu ID ổn định`);
 if(!row.source||typeof row.source.document!=="string"||!Number.isInteger(row.source.page)||row.source.page<1)throw Error(`Mục ${i+1} thiếu trang PDF gốc`);
}
const existing=JSON.parse(fs.readFileSync(outFile,"utf8"));
const oldIds=new Set(existing.map(x=>x.id));
const newIds=new Set();
for(const row of rows){if(oldIds.has(row.id)||newIds.has(row.id))throw Error(`ID trùng (không tự ghi đè): ${row.id}`);newIds.add(row.id);}
const approved=rows.map(({reviewed,...rest})=>rest);
console.log(`Đã thẩm tra cấu trúc ${approved.length} mục ${kind}; hiện có ${existing.length}.`);
if(apply){fs.writeFileSync(outFile,JSON.stringify([...existing,...approved],null,2)+"\n");console.log(`Đã ghi ${outFile}. Chạy npm run content:check để xác thực.`);}
else console.log("DRY RUN: thêm --apply để nhập vào dữ liệu web (sau khi kiểm tra nội dung PDF).");
