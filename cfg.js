(()=>{const q=s=>document.querySelector(s),L=(v,e)=>lang=="en"?e:v;
const NAMES={vi:"tiếng Việt",en:"tiếng Anh",zh:"tiếng Trung",auto:"cả tiếng Việt, tiếng Anh và tiếng Trung"};
let saved={};
document.head.insertAdjacentHTML("beforeend",`<style>#cfg{background:var(--sf);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin-bottom:22px;display:flex;flex-direction:column;gap:10px;width:100%;max-width:760px;text-align:left;flex-shrink:0}
#cfg .r{display:flex;gap:14px;align-items:center;flex-wrap:wrap}#cfg label{justify-content:flex-start;white-space:nowrap}#cfg #ind,#cfg #vocab,#cfg #tname{flex:1;min-width:200px;width:auto}#cfg #terms{width:100%}#cfg .mini{font-size:12px;color:var(--mut)}#file{overflow:auto;justify-content:safe center}.box{padding:32px}</style>`);
const c=document.createElement("div");c.id="cfg";
c.innerHTML=`<b id="ct"></b><div class="r" id="r1"></div><div class="r"><select id="ind"></select></div><div class="r mini" id="have" hidden><span></span><button id="ed"></button><button id="rm"></button></div><div class="r" id="new" hidden><input id="tname"><button id="cp"></button><button id="ps"></button><textarea id="terms" rows="3" hidden></textarea><button id="sv" class="pri" hidden></button></div><div class="r" id="r3"></div>`;
const ml=q("#ml").parentElement,num=q("#num").parentElement,own=q("#vocab"),mix=q("#mixl");
c.querySelector("#r1").append(ml,mix);c.querySelector("#r3").append(num,own);q("#idle").prepend(c);
const lg=()=>q("#ml").value;
const termsOf=n=>saved[n]?saved[n][lg()]||"":"";
function paint(){const v=q("#ind").value,S=q("#ind");S.textContent="";[["",L("Ngành / chủ đề: chưa chọn","Industry / topic: none")],...Object.keys(saved).map(k=>[k,k]),["+",L("Khác – nhập tay…","Other – type it…")]].forEach(([a,b])=>S.add(new Option(b,a)));S.value=saved[v]||v=="+"?v:"";
q("#ct").textContent=L("Thiết lập cuộc họp","Meeting setup");q("#tname").placeholder=L("Nhập ngành, ví dụ: chuyển phát nhanh","Industry, e.g. express delivery");own.placeholder=L("Từ riêng: tên người, dự án","Your own words: people, projects");q("#terms").placeholder=L("Dán danh sách thuật ngữ vào đây","Paste the term list here");
q("#cp").textContent=L("① Chép lệnh","① Copy prompt");q("#ps").textContent=L("② Dán thuật ngữ","② Paste terms");q("#sv").textContent=L("Lưu ngành","Save");q("#ed").textContent=L("Sửa","Edit");q("#rm").textContent=L("Xóa","Delete");pick()}
function pick(){const v=q("#ind").value;q("#new").hidden=v!="+";q("#terms").hidden=q("#sv").hidden=true;q("#have").hidden=!saved[v];
if(saved[v]){const n=termsOf(v).split(",").filter(x=>x.trim()).length;q("#have span").textContent=n?n+L(" thuật ngữ cho ngôn ngữ này"," terms for this language"):L("Chưa có thuật ngữ cho ngôn ngữ này, bấm Sửa để thêm.","No terms for this language yet. Press Edit.")}}
const open=()=>{q("#terms").hidden=q("#sv").hidden=false;q("#terms").focus()};
q("#ind").onchange=()=>{q("#tname").value=q("#terms").value="";localStorage.ind=q("#ind").value;pick()};
q("#ed").onclick=()=>{const v=q("#ind").value;q("#new").hidden=false;q("#have").hidden=true;q("#tname").value=v;q("#terms").value=termsOf(v);open()};
q("#rm").onclick=async()=>{const v=q("#ind").value;if(!confirm(L("Xóa ngành ","Delete ")+v+"?"))return;delete saved[v];await api().terms_save(saved);q("#ind").value="";paint()};
q("#cp").onclick=e=>{const n=q("#tname").value.trim();if(!n)return q("#tname").focus();navigator.clipboard.writeText(`Liệt kê 30 thuật ngữ và tên viết tắt hay gặp trong cuộc họp ngành "${n}", bằng ${NAMES[lg()]}. Chỉ trả về đúng một dòng, cách nhau bằng dấu phẩy, không giải thích.`);e.target.textContent=L("✓ Đã chép","✓ Copied")};
q("#ps").onclick=open;
q("#sv").onclick=async()=>{const n=q("#tname").value.trim();if(!n||n=="+")return q("#tname").focus();(saved[n]||={})[lg()]=q("#terms").value.replace(/\s+/g," ").trim();await api().terms_save(saved);localStorage.ind=n;paint();q("#ind").value=n;pick()};
// gợi ý gửi cho model: từ riêng đặt cuối để không bị cắt mất
window.promptText=()=>{const v=q("#ind").value,name=v=="+"?q("#tname").value.trim():v,mine=own.value.trim().slice(0,200);return [(termsOf(v)||name).slice(0,450-mine.length),mine].filter(x=>x).join(", ")};
const place=()=>{const host=!q("#file").hidden?q("#file"):q("#idle");if(c.parentElement!=host)host.prepend(c);mix.style.display=lg()=="auto"?"flex":"none"};
new MutationObserver(place).observe(q("#file"),{attributes:true,attributeFilter:["hidden"]});
q("#ml").addEventListener("change",()=>{place();pick()});
document.querySelectorAll("#ln button").forEach(b=>b.addEventListener("click",paint));
addEventListener("pywebviewready",async()=>{saved=await api().terms_load();paint();q("#ind").value=saved[localStorage.ind]?localStorage.ind:"";pick();place()});
paint();place()})();
