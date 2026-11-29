#!/usr/bin/env python3
"""Adaptable, provenance-preserving candidate extraction for N2 volume 3.

This is deliberately *not* a blind content validator. It extracts candidates,
marks all as unreviewed, records diagnostics and never fills unknown readings
or meanings from imagination. Supports text PDFs, a changed table layout, and
image-only pages through optional Japanese/Vietnamese OCR.
"""
from __future__ import annotations

import collections
import re
import statistics
import unicodedata
from dataclasses import dataclass

JP = re.compile(r'[\u3400-\u9fff々〆ヵヶぁ-ゖァ-ヺ]')
KANJI = re.compile(r'[\u3400-\u9fff々〆]')
KANA = re.compile(r'[ぁ-ゖァ-ヺー・]')
ONLY_KANA = re.compile(r'^[ぁ-ゖァ-ヺー・.\s]+$')
VIET = re.compile(r'[À-ỹĐđ]')
VIET_WORD = re.compile(r'[A-Za-zÀ-ỹĐđ]{3,}')
CIRCLED = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'
TITLE = re.compile(r'(?:語彙|単語|言葉|ことば|新出語|新出単語|TỪ\s*VỰNG|TỪ\s*MỚI)', re.I)
GRAMMAR_TITLE = re.compile(r'(?:文法|⽂法|NGỮ\s*PHÁP|GRAMMAR)', re.I)
LESSON = re.compile(r'(?:第\s*([0-9０-９一二三四五六七八九十]+)\s*課|BÀI\s*([0-9]{1,2}))', re.I)
META = re.compile(r'(?:NGÂN SAKUMI|TIẾNG NHẬT MỖI NGÀY|KHÓA HỌC N2|FB:|https?://|\bN2\b|目次|索引|もくじ)', re.I)
GRAMMAR_PATTERN = re.compile(r'(?:[〜～~]\s*)[\u3400-\u9fff々ぁ-ゖァ-ヺー\s・/（）()]+')


def norm(s: str) -> str:
    return unicodedata.normalize('NFKC', str(s)).replace('~', '〜').strip()


def key(s: str) -> str:
    return re.sub(r'\s+', '', norm(s)).lower()


def jp_ratio(s: str) -> float:
    t = re.sub(r'\s+', '', s)
    return sum(bool(JP.search(c)) for c in t) / max(1, len(t))


def lines_from_page(page, ocr='auto', ocr_languages='jpn+vie', dpi=150):
    """Return text, geometry lines, OCR-used, OCR warning.

    OCR is a last resort: only invoked on a page that has almost no selectable
    text. A missing Tesseract installation is reported, not swallowed.
    """
    text = page.get_text('text', sort=True)
    used = False
    warning = ''
    textpage = None
    # Some scans have a selectable header/watermark but image-only lesson body.
    # Trigger OCR when Japanese body text is nearly absent, not just when empty.
    if (ocr in ('auto', 'force') and (ocr == 'force' or len(text.strip()) < 75 or len(JP.findall(text)) < 5)
            and page.get_images(full=True)):
        try:
            textpage = page.get_textpage_ocr(language=ocr_languages, dpi=dpi, full=True)
            text = page.get_text('text', sort=True, textpage=textpage)
            used = True
        except Exception as e:
            warning = f'OCR unavailable: {type(e).__name__}: {str(e)[:160]}'
    blocks = page.get_text('dict', textpage=textpage)['blocks']
    out = []
    for b in blocks:
        for lin in b.get('lines', []):
            spans = [s for s in lin.get('spans', []) if s.get('text', '').strip()]
            if not spans:
                continue
            spans.sort(key=lambda s:s['bbox'][0])
            raw = norm(''.join(s['text'] for s in spans))
            if not raw:
                continue
            rect = (min(s['bbox'][0] for s in spans), min(s['bbox'][1] for s in spans),
                    max(s['bbox'][2] for s in spans), max(s['bbox'][3] for s in spans))
            out.append({'text':raw,'x':rect[0],'y':rect[1], 'right':rect[2], 'bottom':rect[3],
                        'size':max(s['size'] for s in spans),'spans':spans})
    out.sort(key=lambda x:(round(x['y']/3),x['x']))
    return text, out, used, warning


def get_lesson(text: str, current=None):
    found = LESSON.search(text)
    if found:
        value = next((v for v in found.groups() if v), '')
        value = norm(value)
        try:
            return int(value)
        except ValueError:
            return {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10}.get(value,current)
    return current


def source(file: str, page_number: int):
    return {'document':file,'page':page_number}


def first_kana(txt: str) -> str:
    m=re.search(r'(?<![ぁ-ゖァ-ヺ])[ぁ-ゖァ-ヺー・]{2,25}',txt)
    return m.group(0) if m else ''


def first_vi(txt: str) -> str:
    parts = re.split(r'\n|[;；]',txt)
    for part in parts:
        part=part.strip(' →:-–—\t')
        if 2 <= len(part) < 130 and VIET_WORD.search(part) and (VIET.search(part) or len(re.findall('[A-Za-z]',part))>3):
            if not META.search(part) and jp_ratio(part)<0.25:
                return part
    return ''


def is_vocab_head(s: str) -> bool:
    s=norm(s).strip('・•◦ \t')
    if not s or len(s)>40 or META.search(s) or TITLE.search(s) or GRAMMAR_TITLE.search(s) or LESSON.search(s):return False
    if s.startswith(('→','⇒','※','例','練習','問題')):return False
    if jp_ratio(s)<0.45 or not JP.search(s):return False
    if s.count('。') or s.count('、') > 1 or len(s)>25:return False
    if re.fullmatch(r'[ぁ-ゖァ-ヺー・\s]+',s):return False
    # Strip part-of-speech labels and parentheses, but do not accept a sentence.
    s=re.sub(r'\s*(?:名詞|形容詞|副詞|動詞|\b名\b|\b動\b)\s*$', '', s)
    if re.search(r'[\s][はがをにでとへも]',s) and len(s)>9:return False
    return bool(re.match(r'^[一-龯々〆ヵヶぁ-ゖァ-ヺー・（）()\s]+$',s))


def clean_word(s: str):
    s=norm(s)
    s=re.sub(r'^[\s\u2460-\u2473\d.、）)]+','',s)
    s=re.sub(r'\s*(?:名詞|動詞|形容詞|副詞|名|動|形|副)$','',s)
    s=re.sub(r'[（(]([ぁ-ゖァ-ヺー・]{2,})[）)]','',s)
    return re.sub(r'\s+','',s).strip('・：:')


def vocab_adaptive(rows, text, filename, pg, lesson, current_mode, width):
    """Detect repeated left-column vocabulary entries regardless of absolute x/font."""
    candidates=[]
    for r in rows:
        t=r['text']
        # Most table entries are a Japanese word in the left 60% of the page.
        if r['x']>width*.60 or r['size']<9.2 or not is_vocab_head(t):continue
        # If the line is mixed with non-Japanese meaning, pick the first JP chunk.
        if re.search(r'[À-ỹ]',t):continue
        word=clean_word(t)
        if not (1<=len(word)<=22) or not JP.search(word):continue
        candidates.append((r,word))
    if not candidates:return []
    # Join Japanese parts fragmented by furigana / part-of-speech font runs.
    # Only combine same-baseline, immediately adjacent Japanese spans.
    glued=[]
    consumed=set()
    for i,(r,w) in enumerate(candidates):
        if i in consumed:continue
        parts=[(r,w)]
        for j,(o,w2) in enumerate(candidates):
            if j==i or j in consumed or o['x']<=r['x']:continue
            if abs(o['y']-r['y'])<=1.7 and 0 <= o['x']-parts[-1][0]['right'] <= 18 and o['x']<width*.60:
                parts.append((o,w2));consumed.add(j)
        combined=''.join(p[1] for p in parts)
        glued.append((r,combined))
    candidates=glued
    # Repeated column x coordinates are a strong signal of an actual table.
    bins=collections.Counter(round(r['x']/16)*16 for r,_ in candidates)
    major=[x for x,n in bins.items() if n>=3]
    if major:
        selected=[(r,w) for r,w in candidates if min(abs(r['x']-x) for x in major)<=18]
    elif current_mode=='vocabulary' or TITLE.search(text[:1200]):
        selected=candidates
    else:
        selected=[]
    if len(selected)<2 and current_mode!='vocabulary':return []
    if not selected:return []
    selected.sort(key=lambda a:(a[0]['y'],a[0]['x']))
    output=[];seen=set()
    for i,(r,w) in enumerate(selected):
        word=key(w)
        if (word,round(r['y']/8)) in seen:continue
        seen.add((word,round(r['y']/8)))
        # A row ends at the next anchor, or bottom of page.
        next_y=selected[i+1][0]['y'] if i+1<len(selected) else r['y']+65
        next_y=max(next_y,r['y']+10)
        near=[z for z in rows if r['y']-12 <= z['y'] < min(r['y']+120,next_y) and z is not r]
        next_right=[z['text'] for z in near if z['x']>r['x']+50 and JP.search(z['text']) and z['size']>=9]
        vi_rows=[z for z in near if z['x']>=r['x']-12 and (VIET.search(z['text']) or re.search('[A-Za-z]{3,}',z['text'])) and jp_ratio(z['text'])<0.24 and not META.search(z['text'])]
        furi=[z for z in rows if r['y']-14 <= z['y']<r['y']-1 and abs(z['x']-r['x'])<70 and z['size']<r['size']*.85 and ONLY_KANA.fullmatch(z['text'])]
        # Use bracketed reading only if the PDF states it explicitly.
        read_match=re.search(r'[（(]([ぁ-ゖァ-ヺー・]{2,})[）)]',r['text'])
        reading=(read_match.group(1) if read_match else ''.join(z['text'] for z in sorted(furi,key=lambda z:z['x'])))
        if not KANJI.search(w):reading=w
        elif reading:
            p=re.match(r'^[ぁ-ゖァ-ヺー]+',w);s=re.search(r'[ぁ-ゖァ-ヺー]+$',w)
            reading=(p.group() if p else '')+reading+(s.group() if s else '')
        # In two-column PDFs, example translations sit right of the headword;
        # prefer the definition on the left and never treat all-caps Han-Viet as a meaning.
        vi_rows.sort(key=lambda z:(z['x']>r['x']+140, z['y']))
        meaning=next((v for z in vi_rows if (v:=first_vi(z['text'])) and not re.fullmatch(r'[A-ZÀ-ỴĐ\s,.-]+',v)), '')
        example=next((v for v in next_right if len(v)>=5 and ('。' in v or len(v)>=10)), '')
        issues=[]
        for f, val in [('reading',reading),('meaning',meaning),('example',example)]:
            if not val:issues.append(f+'_missing')
        issues.append('layout3_auto_candidate')
        output.append({'type':'vocabulary','word':w,'reading':reading,'meaning':meaning,'example':example,
                       'lesson':lesson,'source':source(filename,pg),'reviewed':False,'issues':issues})
    return output


def kanji_adaptive(rows, text, filename, pg, lesson, width):
    """Detect printed numbered character entries or unusually large solo kanji."""
    if len(text.strip())<30:return []
    # Do not parse the index at the end of the book as new Kanji entries.
    if re.search(r'(?m)^\s*(?:索\s*引|MỤC\s*LỤC|INDEX)\s*$',text,re.I):return []
    sizes=[r['size'] for r in rows if 9<=r['size']<=35]
    baseline=statistics.median(sizes) if sizes else 11
    nums=[]
    for r in rows:
        if r['x']>width*.45:continue
        m=re.match(r'^\s*([①-⑳]|\d{1,3})[.、．)）]?\s*([一-龯々〆])?\s*$',r['text'])
        if m:
            n=CIRCLED.index(m.group(1))+1 if m.group(1) in CIRCLED else int(m.group(1))
            if 1<=n<=999:nums.append((r,n,m.group(2)))
        m2=re.match(r'^\s*([①-⑳]|\d{1,3})[.、．)）]\s*([一-龯々〆])(?:\s|$)',r['text'])
        if m2:
            n=CIRCLED.index(m2.group(1))+1 if m2.group(1) in CIRCLED else int(m2.group(1))
            nums.append((r,n,m2.group(2)))
    chars=[r for r in rows if r['x']<width*.63 and re.fullmatch(r'[一-龯々〆]',r['text'].strip())
           and r['size']>=max(15.0,baseline*1.5)]
    results=[];seen=set()
    # Prefer numbered characters. Otherwise accept extra-large standalone glyphs.
    anchors=[]
    for nrow,n,embedded in nums:
        if embedded:anchors.append((nrow,embedded,n));continue
        nearby=[r for r in rows if (re.fullmatch(r'[一-龯々〆]',r['text'].strip())
                        and abs(r['y']-nrow['y'])<33 and nrow['x']-10<=r['x']<width*.62)]
        nearby.sort(key=lambda r:(abs(r['y']-nrow['y']),-r['size']))
        if nearby:anchors.append((nearby[0],nearby[0]['text'],n))
    if not anchors:
        anchors=[(r,r['text'],None) for r in chars]
    for anchor,char,n in anchors:
        if (char,round(anchor['y']/10)) in seen:continue
        seen.add((char,round(anchor['y']/10)))
        near=[r for r in rows if abs(r['y']-anchor['y'])<76 and r is not anchor and r['x']<width*.92]
        near.sort(key=lambda r:(abs(r['y']-anchor['y']),r['x']))
        hv=next((r['text'] for r in near if 1<=len(r['text'])<28 and re.fullmatch(r'[A-ZÀ-ỴĐ\s,.-]+',r['text']) and re.search(r'[A-ZÀ-ỴĐ]',r['text']) and not META.search(r['text'])), '')
        on=next((r['text'] for r in near if re.fullmatch(r'[ァ-ヺー・.\s]{2,25}',r['text'])), '')
        kun=next((r['text'] for r in near if re.fullmatch(r'[ぁ-ゖー・.\s]{2,25}',r['text'])), '') or '—'
        # Capture only clearly labeled meaning/example; do not guess semantics.
        meaning=''
        for r in near:
            if re.match(r'^(?:意味|Nghĩa|NGHĨA)\s*[:：]',r['text'],re.I):
                meaning=re.split('[:：]',r['text'],maxsplit=1)[-1].strip();break
        example=next((r['text'] for r in near if r['text'].startswith(('→','⇒')) and JP.search(r['text'][1:])), '')
        issues=['layout3_auto_candidate']
        for field,val in [('hanviet',hv),('on',on),('meaning',meaning),('example',example)]:
            if not val:issues.append(field+'_missing')
        results.append({'type':'kanji','char':char,'hanviet':hv,'on':on,'kun':kun,'meaning':meaning,'example':example,
                        'number':n,'lesson':lesson,'source':source(filename,pg),'reviewed':False,'issues':issues})
    return results


def grammar_adaptive(rows, text, filename, pg, lesson, mode):
    """Recover explicit grammar headings not present in the hard-coded volume-1 TOC."""
    results=[];seen=set()
    has_grammar=mode=='grammar' or GRAMMAR_TITLE.search(text[:1100])
    for i,r in enumerate(rows):
        raw=r['text'];t=raw.strip()
        if len(t)>85 or not JP.search(t):continue
        if r['x']>305 or r['size']<10.5:continue
        # Require a grammar marker or a numbered pattern within grammar sections.
        numbered=bool(re.match(r'^[①-⑳\d]+\s*[.．、)）]',t))
        pat=GRAMMAR_PATTERN.search(t)
        if pat:
            p=pat.group(0).strip(' .、:：')
            p=re.sub(r'\s+','',p)
        elif has_grammar and numbered and r['size']>=13 and r['x']<180 and r['y']<300:
            candidate=re.sub(r'^[①-⑳\d]+\s*[.．、)）]\s*','',t)
            if JP.search(candidate) and 3<=len(candidate)<=35 and not candidate.endswith('。'):
                p='〜'+candidate
            else:continue
        else:continue
        if not p.startswith('〜') or not(3<=len(p)<=48) or p.count('〜')>3:continue
        if (p,pg) in seen:continue
        # Heading must be visually prominent or numbered; ignore examples using 〜.
        neighbor_number=any((z is not r and abs(z['y']-r['y'])<3 and z['x']<r['x'] and 0<=r['x']-z['right']<42 and re.fullmatch(r'[①-⑳\d]+[.．、)）]?',z['text'])) for z in rows)
        if not numbered and not neighbor_number and r['size']<14.0:continue
        if not has_grammar and not numbered and not neighbor_number:continue
        if not numbered and not neighbor_number and (r['x']>165 or r['y']>315):continue
        if numbered and r['size']<13 and not pat:continue
        if r['x']>350 and not numbered:continue
        seen.add((p,pg))
        tail=[z for z in rows[i+1:] if z['y']>=r['y']-1][:30]
        vi=[z['text'] for z in tail if VIET.search(z['text']) and not META.search(z['text']) and jp_ratio(z['text'])<0.2]
        example=next((z['text'] for z in tail if z['text'].endswith('。') and JP.search(z['text']) and len(z['text'])>11),'')
        meaning=next((first_vi(z) for z in vi if first_vi(z)),'')
        translation=next((z for z in vi if z!=meaning and len(z)>10),'')
        usage=''
        issues=['layout3_auto_candidate']
        for field,val in [('meaning',meaning),('usage',usage),('example',example),('translation',translation)]:
            if not val:issues.append(field+'_missing')
        results.append({'type':'grammar','pattern':p,'meaning':meaning,'usage':usage,
                        'example':example,'translation':translation,'lesson':lesson,
                        'source':source(filename,pg),'reviewed':False,'issues':issues})
    return results


def extract_volume3(doc, filename, category, ocr='auto', ocr_languages='jpn+vie', dpi=150):
    items=[];stats=[];lesson=None;mode=None;in_index=False
    for ix,page in enumerate(doc):
        pg=ix+1
        text,rows,ocr_used,ocr_warning=lines_from_page(page,ocr,ocr_languages,dpi)
        # Stop when the Kanji index begins: index rows look like numbered entries.
        if category=='kanji' and re.search(r'索\s*引',text[:450]):in_index=True
        if in_index:
            stats.append({'page':pg,'textChars':len(text.strip()),'spanLines':len(rows), 'ocrUsed':ocr_used, 'ocrWarning':ocr_warning, 'mode':'index_skipped','items':{}})
            continue
        # Many books include a cover/TOC. Avoid extracting titles and page references.
        lesson=get_lesson(text,lesson)
        top=text[:1100]
        if TITLE.search(top):mode='vocabulary'
        if GRAMMAR_TITLE.search(top):mode='grammar'
        # For vol 3, detect table-like lexical pages even without the header.
        if category=='kanji':
            found=kanji_adaptive(rows,text,filename,pg,lesson,page.rect.width) if ix>=2 else []
        else:
            if ix<3:found=[]
            elif mode=='grammar':found=grammar_adaptive(rows,text,filename,pg,lesson,mode)
            else:
                found=vocab_adaptive(rows,text,filename,pg,lesson,mode,page.rect.width)
                # Also allow explicit grammar headings even when TOC does not label sections.
                gram=grammar_adaptive(rows,text,filename,pg,lesson,mode)
                found+=gram
        items+=found
        stats.append({'page':pg,'textChars':len(text.strip()),'spanLines':len(rows),
                      'ocrUsed':ocr_used,'ocrWarning':ocr_warning,'mode':mode,
                      'items':dict(collections.Counter(it['type'] for it in found))})
    return items,stats
