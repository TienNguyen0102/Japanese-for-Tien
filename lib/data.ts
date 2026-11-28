/**
 * Dữ liệu website được nạp từ JSON; một phần trích xuất PDF chưa được rà soát đầy đủ.
 * KHÔNG đọc PDF trực tiếp trong trình duyệt hoặc trong lần deploy.
 * Luồng nhập liệu: materials/ -> scripts/build_catalog_draft.py ->
 * .generated/catalog-draft.json -> scripts/publish-draft.mjs -> data/*.json
 */
import vocabJson from "@/data/vocabulary.json";
import kanjiJson from "@/data/kanji.json";
import grammarJson from "@/data/grammar.json";
export type Origin = {document: string; page: number};
export type ContentMeta = {reviewed?:boolean;issues?:string[];lesson?:number|null;volume?:number|null;legacy?:boolean};
export type Vocab = {id:string;word:string;reading:string;meaning:string;example:string;source?:Origin} & ContentMeta;
export type Kanji = {id:string;char:string;hanviet:string;on:string;kun:string;meaning:string;example:string;source?:Origin} & ContentMeta;
export type Grammar = {id:string;pattern:string;meaning:string;usage:string;example:string;translation:string;exercise?:{prompt:string;answer:string;alternatives?:string[]};source?:Origin} & ContentMeta;
export const vocabulary: Vocab[] = vocabJson;
export const kanji: Kanji[] = kanjiJson;
export const grammar: Grammar[] = grammarJson;
