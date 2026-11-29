#!/usr/bin/env python3
"""Draft full lesson catalog from local N2 PDFs. REVIEW REQUIRED before publication.

Usage: python scripts/build_catalog_draft.py [--source materials] [--out .generated/catalog-draft.json]
Preserves source identifiers and page provenance. Never writes data/*.json automatically.
"""
from __future__ import annotations
import argparse, json, re, unicodedata, collections
from pathlib import Path
import fitz
from extract_volume3 import extract_volume3

BASE=Path(__file__).resolve().parents[1]
CJK=re.compile(r'[一-龯々〆ヵヶ㐀-䶿ぁ-ゖァ-ヺ]')
KANJI=re.compile(r'[一-龯々㐀-䶿]')
KANASEQ=re.compile(r'[ぁ-ゖァ-ヺー・]+')
JP_LINE=re.compile(r'[一-龯々㐀-䶿ぁ-ゖァ-ヺ]')
UPPER_VI=re.compile(r'^[A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯẠ-Ỵ\s,\-/]+$')
HEADER_WORD=re.compile(r'^(?:語彙|⾔葉|言葉|例⽂|例文|復習|会話|第|練習|⽂法|文法|使い⽅|使い方|索引|KHÓA)')
CIRCLED='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'


def norm(s):
    return unicodedata.normalize('NFKC',s).replace('⼀','一').replace('⼈','人').replace('⽇','日').replace('⽂','文').replace('⾒','見').replace('⾃','自').replace('⼊','入').replace('⽣','生').replace('⼿','手').replace('⼤','大').replace('⽅','方').replace('⾦','金').replace('⼥','女').replace('⾔','言').strip()


def spans(page):
    out=[]
    for b in page.get_text('dict')['blocks']:
        for ln in b.get('lines',[]):
            for s in ln['spans']:
                if s['text'].strip():
                    out.append(dict(x=s['bbox'][0],y=s['bbox'][1],w=s['bbox'][2]-s['bbox'][0],size=s['size'],text=norm(s['text'])))
    return sorted(out,key=lambda x:(x['y'],x['x']))


def get_lesson(pages,index):
    for i in range(index,-1,-1):
        m=re.search(r'第\s*([1-9１-９一二三四五六七八九十]+)\s*課',pages[i])
        if m:
            t=norm(m.group(1));return {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}.get(t,int(t) if t.isdigit() else None)
    return None


def vocab_extract(doc,pages,filename):
    items=[]; vocab_on=False
    for ix,page in enumerate(doc):
        text=norm(page.get_text())
        if ix<5: continue
        if re.search(r'語彙\s*[:：]',text):vocab_on=True
        if re.search(r'文法\s*[:：]',text):vocab_on=False
        if re.search(r'^第\s*[1-9１-９]+\s*課',text,re.M):vocab_on=False
        if not vocab_on:continue
        sp=spans(page);lesson=get_lesson(pages,ix)
        # Left-column baseline candidate spans: Japanese characters at 12pt, main left edge.
        anchors=[]
        for s in sp:
            if not (76<=s['x']<=85 and 11.5<=s['size']<12.5 and 100<s['y']<772):continue
            t=s['text'];
            if not CJK.search(t) or HEADER_WORD.search(t):continue
            if not any('a'<=ch<='z' or 'A'<=ch<='Z' for ch in t) and len(t)<1:continue
            # Many normal title blocks: Vietnamese sense lines use Latin only; section labels are at x>100
            if any(abs(s['y']-a['y'])<2 for a in anchors):continue
            anchors.append(s)
        for i,anchor in enumerate(anchors):
            y=anchor['y']; next_y=anchors[i+1]['y'] if i+1<len(anchors) else 783
            same=[s for s in sp if 75<=s['x']<=210 and abs(s['y']-y)<1.7 and 11.5<=s['size']<12.5]
            same.sort(key=lambda x:x['x'])
            raw=''.join(s['text'] for s in same)
            raw=re.split(r'\s+(?:名|動|形|副|慣|接|連|他|自)(?:\s|$)|(?<=[)）])\s*(?:名|動|形|副)(?:\s|$)',raw)[0]
            raw=re.sub(r'\s+[名動形副慣]+$', '', raw)
            raw=raw.replace('（する）','する').replace('(する)','する').replace(' ','').replace('　','')
            raw=re.sub(r'[名動形副]$', '',raw).strip()
            if not CJK.search(raw) or len(raw)>25:continue
            # Search annotations above; if full kana no furigana necessary.
            fur=[s for s in sp if 75<=s['x']<210 and y-9<=s['y']<y-3 and s['size']<8 and re.fullmatch(r'[ぁ-ゖァ-ヺー\s]+',s['text'])]
            fur.sort(key=lambda x:x['x'])
            furi=''.join(s['text'] for s in fur).replace(' ','')
            if not KANJI.search(raw):reading=raw
            elif furi:
                # Preserve kana outside the main Kanji block (prefix and suffix); mixed readings remain review-required
                prefix=re.match(r'^[ぁ-ゖァ-ヺー]+',raw);suffix=re.search(r'[ぁ-ゖァ-ヺー]+$',raw)
                reading=(prefix.group() if prefix else '')+furi+(suffix.group() if suffix else '')
            else:reading=''
            meanings=[];hanviet=''
            for s in sp:
                if 76<=s['x']<210 and y+10<=s['y']<next_y-1 and 11.5<=s['size']<12.5:
                    t=s['text'].strip()
                    if not t or CJK.search(t) or t in ('名','動','形','副'):continue
                    if re.fullmatch(r'[(（].*',t):continue
                    if not meanings and UPPER_VI.fullmatch(t) and len(t)<50: hanviet=t;continue
                    meanings.append(t)
            meanings=[x for x in meanings if not x.startswith(('Þ','→'))]
            meaning=' '.join(meanings[:4]).strip()
            # Within same horizontal row, example column. First large-font JP line(s).
            right=[s for s in sp if s['x']>=210 and y-7<=s['y']<next_y-4 and s['size']>=11.5]
            right.sort(key=lambda x:(round(x['y']/3),x['x']))
            jp=[]
            for s in right:
                st=s['text'].strip()
                if st.startswith(('Þ','⇒','→')):break
                if JP_LINE.search(st) and not ('：' in st and len(st)<15 and re.search('[À-ỵ]',st)):
                    jp.append(st)
                elif jp:break
            ex=''.join(jp[:3]).strip()
            notes=[]
            if not furi and KANJI.search(raw):notes.append('reading_missing')
            if not meaning:notes.append('meaning_missing')
            if not ex:notes.append('example_missing')
            items.append(dict(type='vocabulary',word=raw,reading=reading,meaning=meaning,example=ex,hanviet=hanviet,lesson=lesson,source={'document':filename,'page':ix+1},reviewed=False,issues=notes))
    return items


def kanji_extract(doc,pages,filename):
    items=[]
    for ix,page in enumerate(doc):
        if ix<3:continue
        if re.search(r"(?m)^\s*索引\s*$",pages[ix]):break
        ws=page.get_text('words');sp=spans(page)
        marks=[]
        for w in ws:
            tx=w[4].strip(' .')
            if w[0]>190:continue
            if tx in CIRCLED:
                num=CIRCLED.index(tx)+1
            elif re.fullmatch(r'[0-9]{1,3}',tx):
                num=int(tx)
            else:continue
            if not 1<=num<=500 or not 79<w[1]<758:continue
            marks.append((num,w[1],w[0]))
        if not marks:continue
        for j,(num,y,x) in enumerate(marks):
            y_end=marks[j+1][1] if j+1<len(marks) else 779
            # prominent character near number; choose a one-char CJK word around x110-145
            choices=[w for w in ws if 108<=w[0]<159 and y-24<=w[1]<=y+14 and re.fullmatch(r'[一-龯々㐀-䶿]',norm(w[4]))]
            choices.sort(key=lambda w:(abs(w[1]-y),abs(w[0]-127)))
            char=norm(choices[0][4]) if choices else ''
            # Left descriptive column between marker and right examples
            side=[s for s in sp if 157<=s['x']<238 and y-27<=s['y']<y_end-23 and s['size']>=10]
            side.sort(key=lambda s:(s['y'],s['x']))
            hv=next((s['text'] for s in side if UPPER_VI.fullmatch(s['text']) and re.search('[A-ZÀ-Ỵ]',s['text']) and len(s['text'])<30),'')
            reading_side=[s['text'].replace(' ','') for s in side if re.fullmatch(r'[ぁ-ゖァ-ヺー.\s]+',s['text']) or re.fullmatch(r'[ァ-ヺー・\s]+',s['text'])]
            ons=[s for s in reading_side if re.search('[ァ-ヺ]',s)]
            kuns=[s for s in reading_side if re.search('[ぁ-ゖ]',s)]
            # right text: capture first definition and example fragment
            r=[s for s in sp if s['x']>=237 and y-24<=s['y']<y_end-23 and s['size']>=10]
            r.sort(key=lambda s:(s['y'],s['x']))
            clip_txt=norm(page.get_text(clip=fitz.Rect(235,max(80,y-14),540,min(783,y_end-22)),sort=True))
            clip_lines=[q.strip() for q in clip_txt.splitlines() if q.strip()]
            definitions=[q.split(':',1)[1].strip() for q in clip_lines if ':' in q and CJK.search(q.split(':',1)[0]) and len(q.split(':',1)[1].strip())>1]
            examples=[q for q in clip_lines if q.startswith('→') and len(q)>2]
            
            issues=[]
            if not char:issues.append('char_missing')
            if not hv:issues.append('hanviet_missing')
            if not ons:issues.append('on_missing')
            items.append(dict(type='kanji',number=num,char=char,hanviet=hv,on='・'.join(ons[:3]),kun='・'.join(kuns[:4]) if kuns else '—',meaning=definitions[0] if definitions else '',example=examples[0] if examples else '',lesson=get_lesson(pages,ix),source={'document':filename,'page':ix+1},reviewed=False,issues=issues))
    return items


# Explicit heading/page index transcribed from the table of contents of Volume 1.
# This prevents grammar practice questions numbered 1-5 being mistaken for headings.
BOOK1_GRAMMAR = [
 (1,12,'〜につき'),(1,13,'〜を問わず'),(1,14,'〜にもかかわらず'),(1,15,'〜に応じて'),(1,16,'〜にかかわらず'),
 (2,24,'特別な敬語'),(2,26,'お・ご〜願う'),(2,27,'お・ご〜申し上げる'),(2,28,'〜ばと思う'),(2,29,'〜まして'),(2,30,'〜とか'),
 (3,38,'〜ながら（も）'),(3,39,'〜つつ（も）'),(3,42,'〜つつある'),(3,43,'〜ものの/〜とはいうものの'),(3,44,'〜からといって'),
 (4,52,'〜もかまわず'),(4,53,'〜にわたって'),(4,54,'〜を通じて/〜を通して'),(4,56,'〜にそって'),(4,58,'〜にこたえて'),
 (5,66,'〜にしたら'),(5,68,'〜からして'),(5,69,'〜からみると'),(5,71,'〜上'),(5,73,'〜のもと（で/に）'),
 (6,80,'〜ものだ/〜ないものだ（当然）'),(6,81,'〜ものだ/ものではない（忠告・義務）'),(6,83,'〜ものだ/もんだ（回想）'),(6,85,'〜たいものだ（お願い）'),(6,86,'〜ものだ（感嘆）'),
 (7,94,'〜ことに'),(7,96,'〜ことだろう/〜ことか'),(7,97,'〜だけあって'),(7,99,'〜ものがある'),(7,100,'〜ものなら'),
 (8,109,'〜を契機に'),(8,110,'〜にあたって'),(8,112,'〜折に'),(8,113,'〜につけ'),
 (9,121,'〜まい'),(9,124,'〜かねる'),(9,126,'〜かねない'),(9,127,'〜得る'),
]

def grammar_extract(doc,pages,filename):
    items=[]
    if 'QUYỂN 1' in filename.upper() or 'QUYỂN 1'.replace('Ể','E') in filename.upper():
        index=BOOK1_GRAMMAR
    else:
        # The second PDF needs a matching index for robust section segmentation.
        # Recognizable headings still enter the review queue; they are not published automatically.
        index=[]
        for ix,page in enumerate(doc):
            if ix<4:continue
            t=norm(page.get_text(sort=True))
            for m in re.finditer(r'(?m)^\s*([1-9])\s*[.．]\s*(〜[^\n]{2,55})',t):
                index.append((get_lesson(pages,ix),ix+1,m.group(2).strip()))
    for lesson,pg,pattern in index:
        if pg>len(doc):continue
        p=doc[pg-1];txt=norm(p.get_text(sort=False));lines=[x.strip() for x in txt.splitlines() if x.strip()]
        # Locate the exact heading in text lines. Furigana can interrupt a title;
        # use the first distinct grammar-prefix under the numbered heading.
        short=pattern.replace('（','(').replace('）',')').split('/')[0]
        needle=short.replace('〜','')[:4]
        sp=spans(p)
        matches=[]
        for v in sp:
            if v['size']<13.0 or v['size']>16.5 or v['x']>260 or v['x']<70:continue
            if ('〜' in v['text'] and (needle in v['text'] or (needle and needle[:2] in v['text']))) or (pattern=='特別な敬語' and '特別' in v['text']):
                matches.append(v)
        if matches:
            # Prefer nearest heading line to matching number, not examples below.
            headings=[v for v in matches if any(s['x']<v['x'] and abs(s['y']-v['y'])<2 and re.fullmatch('[1-6][.．]?',s['text']) for s in sp)]
            y=(headings or matches)[0]['y']
        else:
            y=100.0
        heading_block=norm(p.get_text(clip=fitz.Rect(70,max(70,y+14),550,min(780,y+86)),sort=True))
        meaning=[]
        for line in heading_block.splitlines():
            line=line.strip(' •・')
            if not line:continue
            if re.search('使い[方⽅]|例[文⽂]',line):break
            if CJK.search(line) and len(line)<15:continue
            if re.search('[À-ỵ]',line) or (2<len(line)<100 and re.match('^(Khi|Xin|Có thể|Vì|Nên|Rất|Trong|Cứ|Bất kể|Mặc dù|Quá|Ao ước|Không)',line)):
                meaning.append(line)
        meaning=' '.join(meaning[:2])[:260].strip()
        # Read an example block; when the main page has no examples, inspect the next page.
        example='';translation='';usage=''
        for offset in [0,1]:
            if pg+offset>len(doc):break
            pt=norm(doc[pg+offset-1].get_text(sort=True))
            match=re.search(r'例文\s*[:：]',pt)
            if not match:continue
            sample=pt[match.end():].split('練習',1)[0]
            rlines=[x.strip() for x in sample.splitlines() if x.strip()]
            for j,x in enumerate(rlines):
                x=x.lstrip('•・* ').strip()
                if CJK.search(x) and len(x)>12 and not x.startswith(('使い','例文')):
                    example=x
                    translation=next((v for v in rlines[j+1:j+6] if re.search('[À-ỵ]',v) and len(v)>8),'')
                    break
            if example:break
        # Source-grounded Vietnamese usage notes (best effort: may be split by ruby).
        if '使い方' in txt:
            tail=txt.split('使い方',1)[1].split('練習',1)[0]
            up=[]
            for l in tail.splitlines():
                l=l.strip()
                if len(l)>18 and re.search('[À-ỵ]',l) and not l.startswith(('Tôi ', 'Bộ ', 'Anh ', 'Cô ', 'Mẹ ', 'Ông ')):
                    up.append(l)
            usage=' '.join(up[-5:])[:600]
        issues=[]
        if not meaning:issues.append('meaning_missing')
        if not example:issues.append('example_missing')
        if not usage:issues.append('usage_missing')
        items.append(dict(type='grammar',pattern=pattern,meaning=meaning,usage=usage,example=example,translation=translation,lesson=lesson,source={'document':filename,'page':pg},reviewed=False,issues=issues))
    return items


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',default=str(BASE/'materials'))
    ap.add_argument('--out',default=str(BASE/'.generated/catalog-draft.json'))
    ap.add_argument('--diagnostics',default=str(BASE/'.generated/extraction-diagnostics.json'))
    ap.add_argument('--ocr',choices=['auto','off','force'],default='auto',help='OCR is only attempted on image-only pages by default')
    ap.add_argument('--ocr-languages',default='jpn+vie')
    ap.add_argument('--require-volume3',action='store_true',help='Fail if volume 3 contains no candidates for an expected subject')
    args=ap.parse_args()
    sources=sorted(Path(args.source).glob('*.pdf'))
    if not sources:raise SystemExit('No PDFs found')
    allitems=[];summary=[];diagnostics=[];volume3_errors=[]
    for f in sources:
        with fitz.open(f) as doc:
            pages=[norm(p.get_text()) for p in doc]
            category='kanji' if 'KANJI' in f.name.upper() else 'vocabulary-grammar'
            is_vol3=bool(re.search(r'HKI\s*3',f.name,re.I))
            if is_vol3:
                items,detail=extract_volume3(doc,f.name,category,ocr=args.ocr,ocr_languages=args.ocr_languages)
                diagnostics.append({'document':f.name,'pages':detail})
                counts=collections.Counter(x['type'] for x in items)
                expected=['kanji'] if category=='kanji' else ['vocabulary','grammar']
                minimum={'kanji':15,'vocabulary':20,'grammar':3}
                missing=[f'{kind} ({counts[kind]} < {minimum[kind]})' for kind in expected if counts[kind]<minimum[kind]]
                if missing:volume3_errors.append(f'{f.name}: too few candidates for {", ".join(missing)}')
            else:
                items=kanji_extract(doc,pages,f.name) if category=='kanji' else vocab_extract(doc,pages,f.name)+grammar_extract(doc,pages,f.name)
            summary.append({'document':f.name,'pages':len(doc),'byType':dict(collections.Counter(x['type'] for x in items))})
            allitems+=items
    out={'status':'DRAFT_REVIEW_REQUIRED','sources':summary,'items':allitems}
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    Path(args.out).write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
    Path(args.diagnostics).parent.mkdir(parents=True,exist_ok=True)
    Path(args.diagnostics).write_text(json.dumps({'sourceSummary':summary,'volume3':diagnostics,'warnings':volume3_errors},indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'sources':summary,'items':len(allitems),'issues':collections.Counter(k for it in allitems for k in it['issues']), 'volume3Warnings':volume3_errors,'diagnostics':args.diagnostics},ensure_ascii=False,indent=2,default=dict))
    if args.require_volume3 and volume3_errors:
        raise SystemExit('Volume 3 extraction incomplete; see diagnostics: '+ '; '.join(volume3_errors))

if __name__=='__main__':main()
