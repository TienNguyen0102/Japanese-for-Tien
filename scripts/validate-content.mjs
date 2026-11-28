import fs from "node:fs";
import path from "node:path";
const root = path.resolve(import.meta.dirname, "..");
const TYPES = {
  vocabulary: ["id", "word", "reading", "meaning", "example"],
  kanji: ["id", "char", "hanviet", "on", "kun", "meaning", "example"],
  grammar: ["id", "pattern", "meaning", "usage", "example", "translation"],
};
const prefix = {vocabulary:"v",kanji:"k",grammar:"g"};
const allIds = new Set();
let errors = 0;
for (const [type, fields] of Object.entries(TYPES)) {
  const file = path.join(root, "data", `${type}.json`);
  const rows = JSON.parse(fs.readFileSync(file, "utf8"));
  if (!Array.isArray(rows)) {console.error(`${file} phải là mảng`); errors++; continue;}
  for (const [i, row] of rows.entries()) {
    const id = row?.id;
    if (typeof id !== "string" || !new RegExp(`^${prefix[type]}[0-9]+$`).test(id)) {
      console.error(`${type}[${i}]: id không hợp lệ: ${id}`); errors++;
    }
    if (allIds.has(id)) {console.error(`Trùng ID: ${id}`); errors++;}
    allIds.add(id);
    for (const field of fields) if (typeof row?.[field] !== "string" || (!row[field].trim() && row.reviewed !== false)) {
      console.error(`${type}[${i}].${field} trống/không hợp lệ`); errors++;
    }
    if (row?.source !== undefined) {
      if (typeof row.source.document !== "string" || !Number.isInteger(row.source.page) || row.source.page < 1) {
        console.error(`${type}[${i}].source sai định dạng`); errors++;
      }
    }
    if (type === "grammar" && row.exercise !== undefined) {
      if (typeof row.exercise?.prompt !== "string" || typeof row.exercise?.answer !== "string" || !row.exercise.prompt.includes("＿") || !row.exercise.answer.trim()) {
        console.error(`${type}[${i}].exercise phải có prompt chứa ＿ và answer`); errors++;
      }
    }
  }
  console.log(`${type}: ${rows.length} mục`);
}
if (errors) {console.error(`Phát hiện ${errors} lỗi dữ liệu`); process.exit(1);}
console.log("Kiểm tra cấu trúc dữ liệu: OK. Mục reviewed:false có thể còn thiếu dữ liệu, cần đối chiếu PDF gốc.");
