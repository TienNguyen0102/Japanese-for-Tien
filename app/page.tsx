"use client";
import { useEffect, useMemo, useState } from "react";
import { BookOpen, Check, ChevronLeft, ChevronRight, GraduationCap, House, RotateCcw, Sparkles, Target, ScrollText, CalendarDays, Keyboard, ListChecks } from "lucide-react";
import { vocabulary, kanji, grammar } from "@/lib/data";

type Subject = "vocab" | "kanji" | "grammar";
type Screen = "home" | "study" | "test";
type Mode = "choice" | "typing";
type Daily = { studied:string[]; attempts:number; correct:number };
type Progress = {version:2; completed:string[]; days:Record<string,Daily>; wrong:string[]; correct:string[]};
type Question = {id:string;kind:string; prompt:string; answer:string; options:string[]; tip:string; alternatives?:string[]};
const goals:Record<Subject,number> = {vocab:20,kanji:10,grammar:3};
const labels:Record<Subject,string> = {vocab:"Từ vựng",kanji:"Hán tự",grammar:"Ngữ pháp"};
const content = {vocab:vocabulary,kanji,grammar};
const EMPTY:Progress={version:2,completed:[],days:{},wrong:[],correct:[]};
function dayKey(){const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;}
function unique<T>(arr:T[]){return [...new Set(arr)];}
function shuffled<T>(items:T[],seed=9){const arr=[...items];let z=seed;for(let i=arr.length-1;i>0;i--){z=(z*1664525+1013904223)>>>0;let j=z%(i+1);[arr[i],arr[j]]=[arr[j],arr[i]];}return arr;}
function normalize(s:string){return s.normalize("NFKC").trim().replace(/[\s　]+/g, "").replace(/[。、.!?！？]$/g, "").replace(/[ァ-ヶ]/g,ch=>String.fromCharCode(ch.charCodeAt(0)-96)).replace(/[〜～]/g,"~").toLowerCase();}
function getSaved():Progress{
 if(typeof window==="undefined")return EMPTY;
 try{
  const raw=localStorage.getItem("jft-progress-v2");
  if(raw){const p=JSON.parse(raw) as Progress; if(p.version===2 && p.days && Array.isArray(p.completed))return p;}
  const old=localStorage.getItem("jft-progress-v1");
  if(old){const p=JSON.parse(old) as {date?:string;studied?:string[];wrong?:string[];correct?:string[]};const date=p.date||dayKey();return {version:2,completed:unique(p.studied||[]),days:{[date]:{studied:unique(p.studied||[]),attempts:0,correct:0}},wrong:unique(p.wrong||[]),correct:unique(p.correct||[])};}
 }catch{ /* Invalid local data: begin with an empty progress record. */ }
 return {...EMPTY,days:{}};
}
function choices<T>(items:T[],current:T,get:(a:T)=>string,seed:number){return shuffled(unique([get(current),...shuffled(items.filter(x=>x!==current),seed).map(get).filter(x=>x!==get(current)) ]).slice(0,4),seed+11);}
function buildQuestions(subject:Subject,mode:Mode,ids:string[]):Question[]{
 const chosen=content[subject].filter(v=>ids.includes(v.id));
 if(subject==="vocab")return (chosen as typeof vocabulary).flatMap((v,i)=>{
  const mc:Question={id:`${v.id}:meaning`,kind:"Chọn nghĩa đúng",prompt:v.word,answer:v.meaning,options:choices(vocabulary,v,x=>x.meaning,i+33),tip:`${v.reading} · ${v.example}`};
  const typed:Question={id:`${v.id}:type`,kind:v.word===v.reading?"Gõ từ tiếng Nhật":"Gõ từ tiếng Nhật theo nghĩa",prompt:`${v.meaning}`,answer:v.word,options:[],tip:`${v.reading} · ${v.example}`};
  const rd:Question={id:`${v.id}:reading`,kind:"Chọn cách đọc đúng",prompt:v.word,answer:v.reading,options:choices(vocabulary,v,x=>x.reading,i+67),tip:v.meaning};
  return mode==="typing"?[typed]:v.word===v.reading?[mc]:[mc,rd];
 });
 if(subject==="kanji")return (chosen as typeof kanji).flatMap((k,i)=>{
  const meaning:Question={id:`${k.id}:meaning`,kind:"Chọn nghĩa Hán tự",prompt:k.char,answer:k.meaning,options:choices(kanji,k,x=>x.meaning,i+14),tip:`${k.hanviet} · ${k.example}`};
  const rd:Question={id:`${k.id}:on`,kind:mode==="typing"?"Nhập âm On":"Chọn âm On",prompt:k.char,answer:k.on,options:mode==="typing"?[]:choices(kanji,k,x=>x.on,i+41),tip:`Âm Kun: ${k.kun}. ${k.example}`};
  return mode==="typing"?[rd]:[meaning,rd];
 });
 const grammarFills:Record<string,{prompt:string;answer:string}>={
  g01:{prompt:"本日は定休日＿＿、お休みです。",answer:"につき"},
  g02:{prompt:"年齢＿＿、誰でも参加できます。",answer:"を問わず"},
  g03:{prompt:"毎日遊んでいた＿＿、テストで100点を取った。",answer:"にもかかわらず"},
  g04:{prompt:"時代の変化＿＿、考え方も変わる。",answer:"に応じて"},
  g05:{prompt:"経験のあるなし＿＿、誰でも参加できる。",answer:"にかかわらず"},
  g06:{prompt:"書類を作成したので、ご確認＿＿。",answer:"願います"},
  g07:{prompt:"今回の結果について、ご報告＿＿。",answer:"申し上げます"},
  g08:{prompt:"お時間があるときにご返信＿＿。",answer:"いただければと思います"},
  g09:{prompt:"知ってい＿＿、何も言わなかった。",answer:"ながら"},
  g10:{prompt:"悪いと知り＿＿、やめられなかった。",answer:"つつも"}
 };
 return (chosen as typeof grammar).flatMap((g,i)=>{
  const fillData=grammarFills[g.id];
  const meaning:Question={id:`${g.id}:meaning`,kind:"Chọn ý nghĩa",prompt:g.pattern,answer:g.meaning,options:choices(grammar,g,x=>x.meaning,i+8),tip:g.usage};
  const fill:Question={id:`${g.id}:fill`,kind:mode==="typing"?"Gõ mẫu ngữ pháp":"Điền mẫu ngữ pháp",prompt:fillData.prompt,answer:fillData.answer,options:mode==="typing"?[]:shuffled([fillData.answer,...shuffled(Object.entries(grammarFills).filter(([id])=>id!==g.id).map(([,x])=>x.answer),i+18).slice(0,3)],i+32),tip:`${g.meaning} · ${g.example}`};
  return mode==="typing"?[fill]:[meaning,fill];
 });
}
function labelDate(date:string){const [y,m,d]=date.split("-");return `${d}/${m}/${y}`;}
export default function Page(){
 const [screen,setScreen]=useState<Screen>("home"),[subject,setSubject]=useState<Subject>("vocab"),[position,setPosition]=useState(0);
 const [progress,setProgress]=useState<Progress>(EMPTY),[ready,setReady]=useState(false),[today,setToday]=useState("");
 const [mode,setMode]=useState<Mode>("choice"),[onlyWrong,setOnlyWrong]=useState(false),[wrongSnapshot,setWrongSnapshot]=useState<string[]>([]);
 const [questionIndex,setQuestionIndex]=useState(0),[answer,setAnswer]=useState<string|null>(null),[typed,setTyped]=useState(""),[results,setResults]=useState<Record<string,boolean>>({});
 useEffect(()=>{setProgress(getSaved());setToday(dayKey());setReady(true);},[]);
 useEffect(()=>{if(ready)localStorage.setItem("jft-progress-v2",JSON.stringify(progress));},[progress,ready]);
 const date=today||dayKey();const daily=progress.days[date]||{studied:[],attempts:0,correct:0};
 const items=content[subject];const current=items[position];
 const allIds=items.map(item=>item.id);
 const start=allIds.findIndex(id=>!progress.completed.includes(id));
 const suggested=allIds.slice(start===-1?0:start,(start===-1?0:start)+goals[subject]);
 const studiedIds=allIds.filter(id=>progress.completed.includes(id));
 const poolIds=studiedIds.length?studiedIds:suggested;
 const activeQs=useMemo(()=>{const bank=buildQuestions(subject,mode,allIds);const chosen=onlyWrong?bank.filter(q=>wrongSnapshot.includes(q.id)):bank.filter(q=>poolIds.includes(q.id.split(":")[0]));return shuffled(chosen,subject==="vocab"?12:subject==="kanji"?24:36);},[subject,mode,onlyWrong,wrongSnapshot,progress.completed]);
 const q=activeQs[questionIndex];const finished=screen==="test"&&questionIndex>=activeQs.length;
 const score=Object.values(results).filter(Boolean).length;
 const count=(s:Subject)=>content[s].filter(x=>daily.studied.includes(x.id)).length;
 const total=(s:Subject)=>content[s].filter(x=>progress.completed.includes(x.id)).length;
 function switchSubject(s:Subject){setSubject(s);setScreen("study");setOnlyWrong(false);const arr=content[s];const idx=arr.findIndex(x=>!progress.completed.includes(x.id));setPosition(idx===-1?0:idx);}
 function markStudied(){const id=current.id;setProgress(p=>{const old=p.days[date]||{studied:[],attempts:0,correct:0};return {...p,completed:unique([...p.completed,id]),days:{...p.days,[date]:{...old,studied:unique([...old.studied,id])}}};});setPosition(i=>Math.min(i+1,items.length-1));}
 function openTest(wrong=false,nextMode:Mode=mode){setMode(nextMode);setOnlyWrong(wrong);setWrongSnapshot(wrong?[...progress.wrong]:[]);setScreen("test");setQuestionIndex(0);setAnswer(null);setTyped("");setResults({});}
 function submit(a:string){if(answer!==null||!q)return;const yes=normalize(a)===normalize(q.answer)||(q.alternatives||[]).some(x=>normalize(a)===normalize(x));setAnswer(a);setResults(old=>({...old,[q.id]:yes}));setProgress(p=>{const old=p.days[date]||{studied:[],attempts:0,correct:0};return {...p,correct:yes?unique([...p.correct,q.id]):p.correct,wrong:yes?p.wrong.filter(id=>id!==q.id):unique([...p.wrong,q.id]),days:{...p.days,[date]:{...old,attempts:old.attempts+1,correct:old.correct+(yes?1:0)}}};});}
 const history=Object.entries(progress.days).sort((a,b)=>b[0].localeCompare(a[0])).slice(0,7);
 return <main className="shell"><aside className="sidebar"><div className="logo"><span className="logoMark">日</span><span>Japanese<span className="logoAccent"> for Tien</span><small>HỌC TIẾNG NHẬT N2</small></span></div><nav><button className={screen==="home"?"nav active":"nav"} onClick={()=>setScreen("home")}><House size={19}/> Tổng quan</button><div className="navLabel">KHÓA HỌC</div><button className={screen!=="home"&&subject==="vocab"?"nav active":"nav"} onClick={()=>switchSubject("vocab")}><BookOpen size={19}/> Từ vựng</button><button className={screen!=="home"&&subject==="kanji"?"nav active":"nav"} onClick={()=>switchSubject("kanji")}><ScrollText size={19}/> Hán tự Kanji</button><button className={screen!=="home"&&subject==="grammar"?"nav active":"nav"} onClick={()=>switchSubject("grammar")}><GraduationCap size={19}/> Ngữ pháp</button></nav><div className="sideFoot">Quyển 1 · JLPT N2<br/>Lịch sử lưu trên trình duyệt này</div></aside>
 <section className="main"><header className="top"><span className="crumb">KHÔNG GIAN HỌC TẬP <b>/ {screen==="home"?"Tổng quan":labels[subject]}</b></span><span className="pill">🇯🇵 N2 · Quyển 1</span></header>
 {screen==="home"&&<><div className="hero"><div><span className="eyebrow">こんにちは！ CHÀO MỪNG TRỞ LẠI</span><h1>Mỗi ngày một chút,<br/><em>tiếng Nhật tốt hơn.</em></h1><p>Mục tiêu linh hoạt. Lịch sử học không bị xóa khi sang ngày mới.</p><button className="primary" onClick={()=>switchSubject("vocab")}>Bắt đầu học <ChevronRight size={18}/></button></div><div className="heroSymbol">あ<span>学</span></div></div><div className="sectionTitle"><div><span className="eyebrow">MỤC TIÊU CỦA HÔM NAY</span><h2>Lộ trình học tập</h2></div><span className="muted">{labelDate(date)}</span></div><div className="cards">{(["vocab","kanji","grammar"] as Subject[]).map(s=>{const n=count(s),goal=goals[s];return <article className="card" key={s}><div className={`cardIcon ${s}`}>{s==="vocab"?<BookOpen/>:s==="kanji"?<ScrollText/>:<GraduationCap/>}</div><h3>{labels[s]}</h3><p>{s==="vocab"?"Nghĩa, cách đọc và ví dụ":s==="kanji"?"Âm On, Kun và từ ghép":"Cấu trúc và cách dùng"}</p><div className="count"><strong>{n}</strong><span>/ {goal} {s==="grammar"?"mẫu":s==="kanji"?"chữ":"từ"}</span></div><div className="track"><div style={{width:`${Math.min(100,n/goal*100)}%`}}/></div><div className="totalText">Tổng đã học: {total(s)}/{content[s].length}</div><button className="textButton" onClick={()=>switchSubject(s)}>Vào học <ChevronRight size={17}/></button></article>})}</div><div className="infoBox"><Sparkles size={20}/><div><strong>Học linh hoạt, tiến độ lâu dài</strong><p>Mỗi mục chỉ tính một lần trong ngày. Kiến thức đã học và câu sai được ghi nhớ cho lần học sau trên cùng trình duyệt.</p></div></div><div className="history"><h2><CalendarDays size={21}/> Lịch sử 7 ngày gần nhất có hoạt động</h2>{history.length?history.map(([key,entry])=><div className="historyRow" key={key}><strong>{labelDate(key)}</strong><span>{entry.studied.filter(id=>id.startsWith("v")).length} từ · {entry.studied.filter(id=>id.startsWith("k")).length} Kanji · {entry.studied.filter(id=>id.startsWith("g")).length} ngữ pháp</span><span>{entry.attempts?`${entry.correct}/${entry.attempts} đáp án đúng`:"Chưa làm test"}</span></div>):<p className="muted">Chưa có hoạt động nào.</p>}</div></>}
 {screen==="study"&&<><div className="pageHead"><button className="back" onClick={()=>setScreen("home")}><ChevronLeft size={18}/> Tổng quan</button><span className="eyebrow">N2 · QUYỂN 1 · MỞ RỘNG DỮ LIỆU</span><h1>{labels[subject]}</h1><p>{subject==="vocab"?"Từ vựng theo các chủ đề tuyển dụng, công ty và công việc.":subject==="kanji"?"Hán tự về công việc, kinh doanh và kính ngữ.":"Ngữ pháp N2: công thức, cách dùng và ví dụ."}</p></div><div className="studyLayout"><div className="studyPanel"><div className="panelTop"><span>THẺ {position+1} / {items.length}</span><span>Hôm nay: {count(subject)} / {goals[subject]} · Tổng: {total(subject)}</span></div><div className="learningCard">{subject==="vocab"?<><div className="tag">TỪ VỰNG</div><div className="japanese">{vocabulary[position].word}</div><div className="reading">{vocabulary[position].reading}</div><p className="meaning">{vocabulary[position].meaning}</p><div className="example">{vocabulary[position].example}</div></>:subject==="kanji"?<><div className="tag">HÁN TỰ</div><div className="kanjiBig">{kanji[position].char}</div><div className="reading">Âm Hán Việt: {kanji[position].hanviet}</div><p className="meaning">{kanji[position].meaning}</p><div className="kanjiReadings"><span>ON: {kanji[position].on}</span><span>KUN: {kanji[position].kun}</span></div><div className="example">{kanji[position].example}</div></>:<><div className="tag">NGỮ PHÁP</div><div className="japanese grammarJP">{grammar[position].pattern}</div><p className="meaning">{grammar[position].meaning}</p><div className="usage">{grammar[position].usage}</div><div className="example">{grammar[position].example}<br/><span>{grammar[position].translation}</span></div></>}</div>{progress.completed.includes(current.id)&&<p className="learned"><Check size={16}/> Mục này đã được học trước đây</p>}<div className="actions"><button className="secondary" onClick={()=>setPosition(i=>Math.max(0,i-1))} disabled={position===0}><ChevronLeft size={17}/> Trước</button><button className="primary" onClick={markStudied}>Đánh dấu đã học <ChevronRight size={17}/></button><button className="secondary" onClick={()=>setPosition(i=>Math.min(items.length-1,i+1))} disabled={position===items.length-1}>Bỏ qua <ChevronRight size={17}/></button></div></div><div className="rightPanel"><div className="miniCard"><Target size={23}/><h3>Luyện tập ngay</h3><p>Chọn trắc nghiệm hoặc tự gõ đáp án tiếng Nhật.</p><button className="primary full" onClick={()=>openTest(false,"choice")}><ListChecks size={16}/> Trắc nghiệm</button><button className="secondary full" onClick={()=>openTest(false,"typing")}><Keyboard size={16}/> Tự gõ đáp án</button>{progress.wrong.some(id=>id.startsWith(subject==="vocab"?"v":subject==="kanji"?"k":"g"))&&<button className="secondary full" onClick={()=>openTest(true,mode)}><RotateCcw size={16}/> Ôn câu sai ({progress.wrong.filter(id=>id.startsWith(subject==="vocab"?"v":subject==="kanji"?"k":"g")).length})</button>}</div><div className="miniCard small"><strong>Nội dung đã nhập</strong><p>{items.length} mục đã đối chiếu từ tài liệu Quyển 1; các mục còn lại sẽ tiếp tục được nhập và kiểm tra.</p><div className="track"><div style={{width:`${total(subject)/items.length*100}%`}}/></div></div></div></div></>}
 {screen==="test"&&<><div className="pageHead"><button className="back" onClick={()=>setScreen("study")}><ChevronLeft size={18}/> Quay lại học</button><span className="eyebrow">LUYỆN TẬP · {labels[subject].toUpperCase()}</span><h1>{onlyWrong?"Ôn tập câu sai":mode==="typing"?"Tự gõ đáp án":"Trắc nghiệm kiến thức"}</h1><p>{mode==="typing"?"Nhập đáp án bằng tiếng Nhật. Chấp nhận hiragana/katakana tương đương khi kiểm tra cách đọc.":"Chọn phương án đúng rồi xem giải thích."}</p></div>{activeQs.length===0?<div className="quizCard"><h2>Chưa có câu hỏi phù hợp.</h2><p>{onlyWrong?"Chưa có câu sai cho chế độ này.":"Hãy chọn nội dung học trước."}</p><button className="primary" onClick={()=>openTest(false,mode)}>Làm bài kiểm tra</button></div>:finished?<div className="quizCard result"><div className="resultEmoji">🎌</div><h2>Hoàn thành bài kiểm tra!</h2><div className="resultScore">{score} / {activeQs.length}</div><p>Đúng {Math.round(score/activeQs.length*100)}% câu hỏi</p><div className="actions centered"><button className="secondary" onClick={()=>setScreen("study")}>Quay lại học</button><button className="primary" onClick={()=>openTest(false,mode)}>Làm lại <RotateCcw size={17}/></button><button className="secondary" onClick={()=>openTest(true,mode)}>Ôn câu sai</button></div></div>:q?<div className="quizCard"><div className="quizTop"><span>{q.kind}</span><span>Câu {questionIndex+1} / {activeQs.length}</span></div><div className="track quizTrack"><div style={{width:`${questionIndex/activeQs.length*100}%`}}/></div><h2 className="quizPrompt">{q.prompt}</h2>{mode==="choice"?<div className="options">{q.options.map((option,i)=><button key={`${q.id}-${option}`} className={`option ${answer!==null&&normalize(option)===normalize(q.answer)?"correct":answer===option?"incorrect":""}`} disabled={answer!==null} onClick={()=>submit(option)}><span className="optionLetter">{String.fromCharCode(65+i)}</span><span>{option}</span>{answer!==null&&normalize(option)===normalize(q.answer)&&<Check size={18}/>}</button>)}</div>:<form className="typeForm" onSubmit={e=>{e.preventDefault();if(typed.trim())submit(typed);}}><label htmlFor="typed-answer">Đáp án của bạn</label><input id="typed-answer" autoComplete="off" autoCapitalize="off" spellCheck={false} className="typeInput" placeholder="Nhập bằng tiếng Nhật…" value={typed} disabled={answer!==null} onChange={e=>setTyped(e.target.value)}/><button type="submit" className="primary" disabled={answer!==null||!typed.trim()}>Kiểm tra đáp án <Check size={17}/></button></form>}{answer!==null&&<div className={`feedback ${normalize(answer)===normalize(q.answer)?"ok":"bad"}`}><strong>{results[q.id]?"Chính xác!":"Chưa đúng"}</strong><p>Đáp án: {q.answer}</p><p>{q.tip}</p></div>}<div className="actions end">{answer!==null&&<button className="primary" onClick={()=>{setQuestionIndex(i=>i+1);setAnswer(null);setTyped("")}}>{questionIndex===activeQs.length-1?"Xem kết quả":"Câu tiếp theo"}<ChevronRight size={18}/></button>}</div></div>:null}</>}
 <footer>Japanese for Tien · Học N2 từ tài liệu cá nhân · Lưu tiến độ trên thiết bị</footer></section></main>;
}
