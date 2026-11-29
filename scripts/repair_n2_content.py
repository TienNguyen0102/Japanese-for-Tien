#!/usr/bin/env python3
"""Source-grounded repair of Japanese for Tien N2 datasets.

Run AFTER publish-draft. Never fabricate readings/meanings from a dictionary:
only accepts text visibly present in the PDF page attached to an item.
Conservatively discovers large printed Kanji headings that the existing
volume parser missed. All recovered fields stay reviewed:false and carry
repair provenance for subsequent human review.

Usage: python scripts/repair_n2_content.py --materials materials --data data --report reports/n2-repair-audit.json
"""
from __future__ import annotations
import argparse
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path
import fitz

JP = re.compile(r'[\u3400-\u9fff々〆ヵヶぁ-ゖァ-ヺ]')
KANJI = re.compile(r'[\u3400-\u9fff々〆]')
KANA = re.compile(r'^[ぁ-ゖァ-ヺー・.\s]+$')
ON = re.compile(r'^[ァ-ヺー・\s]+$')
HV = re.compile(r'^[A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯẠ-Ỵ\s,./-]{1,32}$')
VI = re.compile(r'[À-ỹĐđ]|\b(?:vì|nên|không|sự|việc|người|được|có|là|một|bởi|cách|để|chọn|tuyển|đảm|khi|của|trong|thể|hợp)\b', re.I)
META = re.compile(r'NGÂN SAKUMI|KHÓA HỌC N2|TIẾNG NHẬT MỖI NGÀY|FB:|https?://|目次|索引|^第\d|^練習', re.I)
FIELDS={'vocabulary':['word','reading','meaning','example'],'kanji':['char','on','kun','hanviet','meaning','example'],'grammar':['pattern','meaning','usage','example','translation']}

def norm(t):
    return unicodedata.normalize('NFKC', str(t or '')).replace('⼀','一').replace('⼈','人').replace('⽇','日').replace('⽂','文').replace('⾒','見').replace('⾃','自').replace('⼊','入').replace('⽣','生').replace('⼿','手').replace('⼤','大').replace('⽅','方').replace('⾦','金').replace('⼥','女').replace('⾔','言').strip()

def searchkey(t):
    return re.sub(r'[\s.（）()、・\-~〜～]+','',norm(t)).replace('⼾','戸')

def is_vi(t):
    s=norm(t)
    return bool(VI.search(s)) and not META.search(s) and not JP.search(s) and len(s) <= 210

def has_kanji(t):return bool(KANJI.search(t))

def fields_empty(rows, fields):
    return {k:sum(not str(r.get(k,'')).strip() for r in rows) for k in fields}

class Corpus:
    def __init__(self, root):
        self.root=Path(root);self.docs={};self.cache={};self.missing_files=set();self.ocr_pages=set();self.ocr_errors=[]
        for p in self.root.glob('*.pdf'):
            try:self.docs[p.name]=fitz.open(p)
            except Exception as e:self.missing_files.add(f'{p.name}: {e}')
    def get(self, name, p):
        if name not in self.docs or not isinstance(p,int) or p<1 or p>len(self.docs[name]):
            self.missing_files.add(name or '[unknown source]');return None
        key=(name,p)
        if key not in self.cache:
            pg=self.docs[name][p-1]
            spans=[]
            textpage=None
            # Last resort only: source PDFs sometimes have a selectable header
            # but image-only lesson body. Never OCR pages with readable JP text.
            rawtext=pg.get_text('text')
            if len(JP.findall(rawtext))<5 and pg.get_images(full=True):
                try:
                    textpage=pg.get_textpage_ocr(language='jpn+vie',dpi=170,full=True)
                    self.ocr_pages.add(key)
                except Exception as exc:
                    self.ocr_errors.append({'document':name,'page':p,'error':str(exc)[:170]})
            for b in pg.get_text('dict',textpage=textpage).get('blocks',[]):
                for line in b.get('lines',[]):
                    for s in line.get('spans',[]):
                        txt=norm(s.get('text'))
                        if txt:
                            x,y,rx,by=s['bbox']
                            spans.append({'text':txt,'x':x,'y':y,'rx':rx,'by':by,'size':s['size']})
            spans.sort(key=lambda z:(z['y'],z['x']))
            self.cache[key]=(pg,spans)
        return self.cache[key]
    def close(self):
        for d in self.docs.values():d.close()


def is_hanviet_label(s):
    t=norm(s).strip()
    return 1 <= len(t) <= 35 and any(ch.isalpha() for ch in t) and all(not ch.isalpha() or ch.isupper() for ch in t) and not JP.search(t)

def only_letters_vi(s):
    return bool(re.search('[A-Za-zÀ-ỹĐđ]',s)) and not JP.search(s)

def vocab_anchor(spans, word, width):
    target=searchkey(word)
    if not target:return None
    cand=[]
    for s in spans:
        if s['x']>width*.48 or not 9.5<=s['size']<=17 or META.search(s['text']):continue
        if not JP.search(s['text']):continue
        # Japanese entries commonly contain multiple same-baseline spans such as
        # 携 + わる, 肝心 + な, or 公平 + (な), followed by a part-of-speech label.
        siblings=sorted([t for t in spans if t is not s and 9.4<=t['size']<=17
                          and abs(t['y']-s['y'])<=1.6 and s['x']<t['x']<s['x']+125],key=lambda t:t['x'])
        chunks=[s['text']]
        end=s['rx']
        for t in siblings:
            if t['x']-end>13:break
            chunks.append(t['text']);end=max(end,t['rx'])
            if end>s['x']+125:break
        joined=''.join(chunks)
        for st in (searchkey(s['text']),searchkey(joined)):
            st=re.sub(r'(?:名詞|動詞|形容詞|副詞|名|動|形|副)$','',st)
            base=re.sub(r'する$','',target)
            if st==target or st==base or (st.startswith(target) and len(st)-len(target)<4) or (len(base)>1 and st.startswith(base) and len(st)-len(base)<4):
                penalty=0 if st==target else 1 if st==base else 2
                # Don't select a stray fragment of the immediately previous word.
                cand.append((penalty,abs(s['size']-12),s['y'],s))
    if not cand:return None
    cand.sort(key=lambda z:z[:3]);return cand[0][3]

def next_vocabulary_anchor(spans, a, width):
    # Other 12pt entries in the same first column, not their inline examples.
    out=[]
    for s in spans:
        if s['x']>width*.47 or s['y']<=a['y']+9 or s['size']<10 or s['size']>14.2 or abs(s['x']-a['x'])>21:continue
        if JP.search(s['text']) and len(s['text'])<35 and not re.search('[。！？]',s['text']):out.append(s['y'])
    return min(out) if out else min(a['y']+105,812)


def recover_vocab(corpus, row):
    src=row.get('source') or {};q=corpus.get(src.get('document'),src.get('page'))
    if not q:return {},['source_missing']
    pg,sp=q;w=pg.rect.width
    a=vocab_anchor(sp,row.get('word',''),w)
    if a is None:return {},['headword_not_found']
    nxt=next_vocabulary_anchor(sp,a,w)
    limit=min(nxt-2,a['y']+110)
    changes={};tags=[]
    if not str(row.get('reading','')).strip():
        word=norm(row.get('word',''))
        if not has_kanji(word):
            value=word
        else:
            # Ruby printed immediately above the matching headword; font size ~6pt.
            fragments=[s for s in sp if a['y']-17<=s['y']<=a['y']-2.0 and s['size']<max(9,a['size']*.82)
                       and a['x']-10<=s['x'] <=a['rx']+20 and KANA.fullmatch(s['text'])]
            fragments.sort(key=lambda x:x['x'])
            ruby=''.join(s['text'] for s in fragments).replace(' ','')
            # PDF may put reading in parenthesis with word, if explicit.
            inline=re.search(r'[（(]([ぁ-ゖァ-ヺー・]{2,})[）)]',a['text'])
            if inline:ruby=inline.group(1)
            prefix=re.match(r'^[ぁ-ゖァ-ヺー]+',word)
            suffix=re.search(r'[ぁ-ゖァ-ヺー]+$',word)
            value=((prefix.group() if prefix else '')+ruby+(suffix.group() if suffix else '')) if ruby else ''
            if value and (len(value)<2 or not KANA.fullmatch(value)):value=''
        if value:
            changes['reading']=value;tags.append('ruby_on_source_page')
    if not str(row.get('meaning','')).strip():
        # The definitions are on following lines in the *same word column*.
        pool=[]
        for s in sp:
            if not a['y']+8<=s['y']<=limit or s['x']>min(w*.46,a['x']+145) or s['x']<a['x']-18:continue
            txt=s['text'].strip()
            if not is_vi(txt) or is_hanviet_label(txt) or txt.startswith(('→','Þ','⇒')):continue
            if len(txt)>145:continue
            pool.append(s)
        pool.sort(key=lambda s:(s['y'],s['x']))
        # Keep the first contiguous definition lines, stop at unrelated blocks.
        if pool:
            selected=[pool[0]]
            for s in pool[1:]:
                if s['y']-selected[-1]['y']>17:break
                selected.append(s)
            meaning=' '.join(s['text'] for s in selected).strip()
            if len(meaning)>2:
                changes['meaning']=meaning;tags.append('vi_definition_on_source_page')
    if not str(row.get('example','')).strip():
        options=[s for s in sp if a['y']-5<s['y']<limit and s['x']>w*.35
                 and JP.search(s['text']) and len(s['text'])>=9 and not META.search(s['text'])]
        options.sort(key=lambda s:s['y'])
        for s in options:
            if '。' in s['text'] or '！' in s['text']:
                changes['example']=s['text'];tags.append('example_on_source_page');break
    return changes,tags


def kanji_heads(sp,width):
    # Large isolated teaching characters (typical 30-36pt font).
    heads=[s for s in sp if 21<=s['size']<=61 and width*.08 <s['x']<width*.63
           and re.fullmatch(r'[一-龯々]',s['text'])]
    # Fallback for a new book layout with smaller characters but explicit
    # numbered Kanji entries (e.g. ①. / 47.).
    markers=[s for s in sp if s['x']<width*.47 and s['size']>=9 and
             re.match(r'^\s*(?:[①-⑳]|\d{1,3})[.、．)）]?\s*$',s['text'])]
    for marker in markers:
        candidates=[s for s in sp if re.fullmatch(r'[一-龯々]',s['text'])
                    and s['size']>=13 and marker['x']-4<=s['x']<marker['x']+190
                    and abs(s['y']-marker['y'])<32]
        # If a marker appears in an exercise table, the character is normally
        # not in a prominent font; requiring ≥13pt reduces false discoveries.
        candidates.sort(key=lambda x:(abs(x['y']-marker['y']),-x['size'],x['x']))
        if candidates:
            selected=candidates[0]
            if not any(x is selected for x in heads):heads.append(selected)
    return sorted(heads,key=lambda x:(x['y'],x['x']))

def kanji_data_from_head(corpus,src,head,sp):
    pg=corpus.get(src['document'],src['page'])[0]
    other=kanji_heads(sp,pg.rect.width)
    nexty=min([z['y'] for z in other if z['y']>head['y']+18]+[pg.rect.height-35])
    near=[z for z in sp if head['y']-9<=z['y']<min(nexty,head['y']+110) and z is not head]
    left=[z for z in near if head['x']+23<z['x']<head['x']+133]
    right=[z for z in near if z['x']>head['x']+106]
    fields={};evidence=[]
    # Preserve ALL printed On readings in their original vertical order.
    # Some Kanji explicitly have two readings (e.g. ハク / ヒョウ).
    readings=[]
    for s in sorted(left,key=lambda z:(z['y'],z['x'])):
        t=s['text'].replace(' ','')
        if ON.fullmatch(t) and 1<=len(t)<=12 and t not in readings:
            readings.append(t)
    if readings:
        fields['on']='・'.join(readings)
        evidence.append('on_next_to_printed_kanji')
    for s in sorted(left,key=lambda z:(abs(z['y']-head['y']),z['x'])):
        t=s['text']
        if not fields.get('hanviet') and is_hanviet_label(t) and not META.search(t):
            fields['hanviet']=t;evidence.append('hanviet_next_to_printed_kanji')
    # A nearby kana ending printed on the left is Kun, not necessarily available.
    for s in sorted(left,key=lambda z:(abs(z['y']-(head['y']+12)),z['x'])):
        t=s['text'].replace(' ','')
        if not fields.get('kun') and re.fullmatch(r'[ぁ-ゖー.]{2,23}',t):fields['kun']=t
    # Definitions are directly after a Japanese word and colon on the right.
    # Source meaning of a Kanji is represented by the first illustrated meaning.
    definitions=[z for z in right if z['y']<head['y']+50 and z['x']>head['x']+103
                 and is_vi(z['text']) and not is_hanviet_label(z['text'])]
    definitions.sort(key=lambda z:(abs(z['y']-(head['y']+1)),z['x']))
    if definitions:
        fields['meaning']=definitions[0]['text'];evidence.append('first_example_gloss_on_source_page')
    # Printed example after a right-hand arrow. Use full same-line Japanese text.
    arrows=[z for z in near if z['text'].strip().startswith(('→','⇒')) and z['x']>head['x']+90]
    arrows.sort(key=lambda z:z['y'])
    for arrow in arrows:
        same=[z for z in near if abs(z['y']-arrow['y'])<3.5 and z['x']>arrow['x']-3 and JP.search(z['text'])]
        same.sort(key=lambda z:z['x'])
        ex=''.join(z['text'] for z in same).strip()
        if len(ex)>=3:
            fields['example']=ex;evidence.append('arrow_example_on_source_page');break
    return fields,evidence


def recover_kanji(corpus,row):
    src=row.get('source') or {};q=corpus.get(src.get('document'),src.get('page'))
    if not q:return {},['source_missing']
    pg,sp=q;heads=[s for s in kanji_heads(sp,pg.rect.width) if s['text']==norm(row.get('char',''))]
    if not heads:return {},['kanji_heading_not_found']
    head=heads[0];fields,tags=kanji_data_from_head(corpus,src,head,sp)
    corrected={k:v for k,v in fields.items() if k!='kun' and v and not str(row.get(k,'')).strip()}
    # Repair an incorrect/incomplete On reading only when the exact source
    # lists the alternatives explicitly next to the printed Kanji heading.
    printed=fields.get('on','')
    current=norm(row.get('on',''))
    if current and printed and current != printed:
        original=[x for x in re.split(r'[・、,/\s]+',current) if x]
        detected=[x for x in re.split(r'[・、,/\s]+',printed) if x]
        if (all(ON.fullmatch(x) for x in detected) and (set(original)-set(detected) or set(detected)-set(original))):
            corrected['on']=printed
            tags.append('corrected_on_from_printed_readings')
    return corrected,tags

def recover_grammar(corpus,row):
    src=row.get('source') or {};q=corpus.get(src.get('document'),src.get('page'))
    if not q:return {},['source_missing']
    pg,sp=q
    lines=[norm(x) for x in pg.get_text('text',sort=True).splitlines()]
    pat=searchkey(row.get('pattern',''))
    # Find original heading and only parse after it, never from preceding exercise.
    pos=next((i for i,s in enumerate(lines) if pat[:max(2,min(len(pat),7))] in searchkey(s)
              and (('〜' in s or '～' in s or '~' in s) and len(s)<95)),None)
    if pos is None:return {},['grammar_heading_not_found']
    tail=lines[pos+1:];changes={};tags=[]
    if not str(row.get('meaning','')).strip():
        header=[]
        for line in tail[:17]:
            if re.search(r'使い[方⽅]|例[文⽂]',line):break
            if is_vi(line) and len(line)<135:header.append(line)
        if header:
            changes['meaning']=header[0];tags.append('grammar_heading_gloss')
    if not str(row.get('usage','')).strip():
        body='\n'.join(tail)
        m=re.search(r'使い[方⽅]\s*[:：]?',body)
        if m:
            s=body[m.end():].split('例文',1)[0].split('例⽂',1)[0].split('練習',1)[0]
            paragraphs=[]
            for line in s.splitlines():
                line=line.strip('•・\t ')
                if is_vi(line) and len(line)>=17:paragraphs.append(line)
            if paragraphs:
                changes['usage']=' '.join(paragraphs)[:700];tags.append('grammar_usage_from_source')
    if not str(row.get('translation','')).strip():
        body='\n'.join(tail)
        m=re.search(r'例[文⽂]\s*[:：]?',body)
        if m:
            for line in body[m.end():].split('練習',1)[0].splitlines():
                if is_vi(line) and len(line)>=15:
                    changes['translation']=line;tags.append('example_translation_from_source');break
    return changes,tags


def volume_for(name):
    m=re.search(r'HKI\s*([123])',name,re.I)
    return int(m.group(1)) if m else None


def scan_missing_kanji(corpus,existing,add=True):
    if not add:return [],{}
    seen={(norm(r.get('char','')),r.get('source',{}).get('document')) for r in existing}
    matches=[];numbers=collections.Counter()
    for name,doc in sorted(corpus.docs.items()):
        if 'KANJI' not in name.upper():continue
        for page_num in range(3,len(doc)+1):
            q=corpus.get(name,page_num)
            if not q:continue
            pg,sp=q
            txt=pg.get_text('text',sort=True)
            if re.search(r'(?m)^\s*索\s*引\s*$',txt):break
            for head in kanji_heads(sp,pg.rect.width):
                char=head['text'];key=(char,name)
                if key in seen:continue
                fields,tags=kanji_data_from_head(corpus,{'document':name,'page':page_num},head,sp)
                # A glyph without printed On/Han-Viet is often a page decoration.
                if not fields.get('hanviet') and not fields.get('on'):continue
                matches.append({'char':char,**fields,'source':{'document':name,'page':page_num},
                                'lesson':None,'volume':volume_for(name),'reviewed':False,
                                'issues':['new_kanji_heading_detected','unverified_source_extraction']})
                seen.add(key);numbers[name]+=1
    return matches,dict(numbers)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--materials',default='materials');parser.add_argument('--data',default='data')
    parser.add_argument('--report',default='reports/n2-repair-audit.json')
    parser.add_argument('--dry-run',action='store_true');parser.add_argument('--no-discover-kanji',action='store_true')
    args=parser.parse_args();root=Path(args.data)
    datasets={t:json.loads((root/(t+'.json')).read_text(encoding='utf-8')) for t in FIELDS}
    before={t:fields_empty(datasets[t],f) for t,f in FIELDS.items()}
    corpus=Corpus(args.materials)
    history=collections.Counter();evidence=collections.Counter();unresolved=[];changes_by_volume=collections.defaultdict(collections.Counter)
    try:
        for kind in FIELDS:
            for row in datasets[kind]:
                if kind!='kanji' and all(str(row.get(field,'')).strip() for field in FIELDS[kind] if field not in {'word','char','pattern','kun'}):continue
                func={'vocabulary':recover_vocab,'kanji':recover_kanji,'grammar':recover_grammar}[kind]
                corrected,tags=func(corpus,row)
                if corrected:
                    for field,val in corrected.items():
                        row[field]=val
                        history[(kind,field)]+=1
                        changes_by_volume[str(volume_for(row.get('source',{}).get('document','')) or 'legacy')][kind+'.'+field]+=1
                    row['reviewed']=False
                    row['repairEvidence']=sorted(set(list(row.get('repairEvidence',[]))+tags))
                    old_issues=row.get('issues') or []
                    row['issues']=sorted(set(i for i in old_issues if not (i.endswith('_missing') and i[:-8] in corrected)))
                    row['issues']=sorted(set(row['issues']+['verify_recovered_fields']))
                    evidence.update(tags)
                elif tags and any(not str(row.get(f,'')).strip() for f in FIELDS[kind]):
                    unresolved.append({'type':kind,'id':row.get('id'),'fieldMissing':[f for f in FIELDS[kind] if not str(row.get(f,'')).strip()],
                                       'source':row.get('source'),'reason':tags})
        candidates,bydoc=scan_missing_kanji(corpus,datasets['kanji'],not args.no_discover_kanji)
        maxid=max((int(''.join(c for c in v['id'] if c.isdigit())) for v in datasets['kanji']),default=0)
        for item in candidates:
            maxid+=1; item['id']=f'k{maxid:04d}'
            for f in ['hanviet','on','kun','meaning','example']:
                item.setdefault(f,'—' if f=='kun' else '')
                if not item[f]:item['issues'].append(f+'_missing')
            datasets['kanji'].append(item)
        # Restore the source-book/page sequence; preserve stable IDs for progress.
        # Python's stable sort keeps the old within-page order untouched.
        datasets['kanji'].sort(key=lambda item:(
            volume_for((item.get('source') or {}).get('document','')) or 99,
            (item.get('source') or {}).get('page',99999)
        ))
        after={t:fields_empty(datasets[t],fs) for t,fs in FIELDS.items()}
        report={'status':'source_grounded_repair_unreviewed','sourceDocuments':{k:len(v) for k,v in corpus.docs.items()},
                'missingSourceFiles':sorted(corpus.missing_files),'ocrPages':len(corpus.ocr_pages),'ocrErrors':corpus.ocr_errors[:35],'before':before,'after':after,
                'recoveredFields':{f'{t}.{f}':n for (t,f),n in sorted(history.items())},
                'changesByVolume':{k:dict(v) for k,v in sorted(changes_by_volume.items())},
                'newKanjiCandidates':len(candidates),'newKanjiByDocument':bydoc,
                'unresolvedExamples':unresolved[:100], 'unresolvedCount':len(unresolved),
                'notes':['Recovered values are from source PDF spans and remain unreviewed.',
                         'Do not use empty/unverified fields as quiz answers.',
                         'Numbered Kanji entries not detected as large glyphs can still be missing.']}
        if not args.dry_run:
            manifest_file=root/'manifest.json'
            if manifest_file.exists():
                manifest=json.loads(manifest_file.read_text(encoding='utf-8'))
                counts=manifest.setdefault('counts',{})
                for kind,items in datasets.items():
                    d=counts.setdefault(kind,{})
                    d['count']=len(items)
                    d['reviewNeeded']=sum(item.get('reviewed') is not True for item in items)
                manifest['latestRepair']={
                    'report':'reports/n2-repair-audit.json',
                    'newKanjiCandidates':len(candidates),
                    'recoveredFieldCount':sum(history.values()),
                    'unresolvedCount':len(unresolved)
                }
                manifest_file.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
            for kind,items in datasets.items():
                (root/(kind+'.json')).write_text(json.dumps(items,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
            p=Path(args.report);p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(json.dumps({k:report[k] for k in ['before','after','recoveredFields','newKanjiCandidates','newKanjiByDocument','missingSourceFiles','unresolvedCount']},indent=2,ensure_ascii=False))
    finally:corpus.close()

if __name__=='__main__':main()
