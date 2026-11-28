/**
 * Dữ liệu website được nạp từ các file JSON đã kiểm tra tại data/.
 * KHÔNG đọc PDF trực tiếp trong trình duyệt hoặc trong lần deploy.
 * Luồng nhập liệu: materials/ -> scripts/extract_review.py ->
 * .generated/review-queue.json -> người duyệt -> scripts/import_reviewed.mjs -> data/*.json
 */
import vocabJson from "@/data/vocabulary.json";
import kanjiJson from "@/data/kanji.json";
import grammarJson from "@/data/grammar.json";
export type Origin = {document: string; page: number};
export type Vocab = {id:string;word:string;reading:string;meaning:string;example:string;source?:Origin};
export type Kanji = {id:string;char:string;hanviet:string;on:string;kun:string;meaning:string;example:string;source?:Origin};
export type Grammar = {id:string;pattern:string;meaning:string;usage:string;example:string;translation:string;exercise?:{prompt:string;answer:string;alternatives?:string[]};source?:Origin};
export const vocabulary: Vocab[] = vocabJson;
export const kanji: Kanji[] = kanjiJson;
export const grammar: Grammar[] = grammarJson;
