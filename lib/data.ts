export type Vocab = { id:string; word:string; reading:string; meaning:string; example:string };
export type Kanji = { id:string; char:string; hanviet:string; on:string; kun:string; meaning:string; example:string };
export type Grammar = { id:string; pattern:string; meaning:string; usage:string; example:string; translation:string };
// Dữ liệu khởi đầu đối chiếu Quyển 1: từ vựng trang 7–8; Kanji trang 3–5; ngữ pháp trang 12–14.
// Các ví dụ rút ngắn là câu luyện tập biên soạn từ mục từ, không phải tất cả trích nguyên văn.
export const vocabulary: Vocab[] = [
  {id:"v01",word:"エントリーする",reading:"エントリーする",meaning:"Ứng tuyển, đăng ký dự tuyển",example:"いくつかの企業にエントリーした。"},
  {id:"v02",word:"アピールする",reading:"アピールする",meaning:"Thể hiện, làm nổi bật bản thân",example:"面接で自分をアピールする。"},
  {id:"v03",word:"対応する",reading:"たいおうする",meaning:"Đối ứng, xử lý, đáp lại",example:"面接の質問に対応する。"},
  {id:"v04",word:"内定",reading:"ないてい",meaning:"Quyết định tuyển dụng",example:"三つの会社から内定をもらった。"},
  {id:"v05",word:"辞退する",reading:"じたいする",meaning:"Từ chối",example:"第一志望以外は辞退した。"},
  {id:"v06",word:"志望する",reading:"しぼうする",meaning:"Có nguyện vọng, mong muốn ứng tuyển",example:"A社の営業を志望している。"},
  {id:"v07",word:"携わる",reading:"たずさわる",meaning:"Tham gia, làm công việc liên quan đến",example:"福祉の仕事に携わりたい。"},
  {id:"v08",word:"生かす",reading:"いかす",meaning:"Phát huy, tận dụng",example:"専門が生かせる仕事をしたい。"},
  {id:"v09",word:"動機",reading:"どうき",meaning:"Động cơ, lý do",example:"志望動機をうまく伝える。"},
  {id:"v10",word:"熱意",reading:"ねつい",meaning:"Sự nhiệt tình, nhiệt huyết",example:"仕事への熱意を伝える。"},
  {id:"v11",word:"協調する",reading:"きょうちょうする",meaning:"Hợp tác, hòa đồng",example:"同僚と協調する。"},
  {id:"v12",word:"肝心な",reading:"かんじんな",meaning:"Quan trọng, cốt yếu",example:"協調性が肝心だ。"},
  {id:"v13",word:"精一杯",reading:"せいいっぱい",meaning:"Hết sức mình",example:"精一杯頑張りたい。"},
  {id:"v14",word:"望ましい",reading:"のぞましい",meaning:"Đáng mong muốn",example:"語学のできる人が望ましい。"},
  {id:"v15",word:"心得る",reading:"こころえる",meaning:"Hiểu rõ, nhận thức được",example:"社会人としての心得を持つ。"},
  {id:"v16",word:"不問",reading:"ふもん",meaning:"Không yêu cầu, không xét đến",example:"経験不問と書いてある。"},
  {id:"v17",word:"制限",reading:"せいげん",meaning:"Giới hạn, hạn chế",example:"年齢の制限は書いていない。"},
  {id:"v18",word:"好ましい",reading:"このましい",meaning:"Được ưa chuộng, thích hợp",example:"黒のスーツが好ましい。"},
  {id:"v19",word:"公平な",reading:"こうへいな",meaning:"Công bằng",example:"採用は公平に決められる。"},
  {id:"v20",word:"せめて",reading:"せめて",meaning:"Ít nhất, tối thiểu",example:"せめて一社だけでも内定が欲しい。"}
];
export const kanji: Kanji[] = [
  {id:"k01",char:"就",hanviet:"TỰU",on:"シュウ",kun:"つく",meaning:"Nhậm chức, đảm nhận",example:"就職（しゅうしょく）— tìm việc"},
  {id:"k02",char:"応",hanviet:"ỨNG",on:"オウ",kun:"こたえる",meaning:"Đáp ứng, phản hồi",example:"応援（おうえん）— cổ vũ"},
  {id:"k03",char:"課",hanviet:"KHÓA",on:"カ",kun:"かす",meaning:"Bài, bộ phận, áp đặt",example:"課題（かだい）— đề tài"},
  {id:"k04",char:"従",hanviet:"TÙNG",on:"ジュウ",kun:"したがう",meaning:"Tuân theo",example:"従業員（じゅうぎょういん）— nhân viên"},
  {id:"k05",char:"採",hanviet:"THẢI / THÁI",on:"サイ",kun:"とる",meaning:"Tuyển dụng, lấy, hái",example:"採用（さいよう）— tuyển dụng"},
  {id:"k06",char:"募",hanviet:"MỘ",on:"ボ",kun:"つのる",meaning:"Chiêu mộ, kêu gọi",example:"募集（ぼしゅう）— tuyển người"},
  {id:"k07",char:"雇",hanviet:"CỐ",on:"コ",kun:"やとう",meaning:"Thuê, tuyển người",example:"解雇（かいこ）— sa thải"},
  {id:"k08",char:"適",hanviet:"THÍCH",on:"テキ",kun:"—",meaning:"Thích hợp, phù hợp",example:"適応（てきおう）— thích ứng"},
  {id:"k09",char:"般",hanviet:"BAN",on:"ハン",kun:"—",meaning:"Chung, phổ biến",example:"一般的（いっぱんてき）— phổ biến"},
  {id:"k10",char:"総",hanviet:"TỔNG",on:"ソウ",kun:"—",meaning:"Tổng hợp, toàn bộ",example:"総合（そうごう）— tổng hợp"}
];
export const grammar: Grammar[] = [
  {id:"g01",pattern:"〜につき",meaning:"Vì, bởi vì…",usage:"Danh từ + につき. Cách nói trang trọng, thường gặp trong thông báo bằng văn bản.",example:"本日は定休日につき、お休みです。",translation:"Vì hôm nay là ngày nghỉ định kỳ nên cửa hàng nghỉ."},
  {id:"g02",pattern:"〜を問わず",meaning:"Bất kể, không phân biệt…",usage:"Danh từ + を問わず. Thường dùng với tuổi tác, quốc tịch hoặc cặp từ đối lập.",example:"年齢を問わず、誰でも参加できます。",translation:"Bất kể tuổi tác, ai cũng có thể tham gia."},
  {id:"g03",pattern:"〜にもかかわらず",meaning:"Mặc dù… nhưng…",usage:"Dùng khi thực tế trái với điều được dự đoán từ hoàn cảnh, thường thể hiện sự ngạc nhiên hoặc bất mãn.",example:"毎日遊んでいたにもかかわらず、テストで100点を取った。",translation:"Mặc dù ngày nào cũng chơi nhưng đã đạt 100 điểm."}
];
