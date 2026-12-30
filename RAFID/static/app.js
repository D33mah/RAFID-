"use strict";
// RAFID UI localization: presentation only. API payloads, event IDs, and exports are unchanged.
const RAFID_AR = {
  "Smart Sensing for Continuous Monitoring and Water Efficiency": "استشعار ذكي للمراقبة المستمرة وكفاءة المياه",
  "● LOCAL PROTOTYPE": "● نموذج أولي محلي",
  "Data source": "مصدر البيانات",
  "Recorded lab replay": "إعادة عرض بيانات المختبر",
  "Live USB sensing": "استشعار مباشر عبر USB",
  "Field simulation": "محاكاة ميدانية",
  "● Connecting": "● جارٍ الاتصال",
  "● API connected": "● واجهة API متصلة",
  "● API offline": "● واجهة API غير متصلة",
  "MONITORING": "المراقبة",
  "DATA SOURCES": "مصادر البيانات",
  "● Live USB / ESP32": "● اتصال مباشر USB / ESP32",
  "● Recorded lab data": "● بيانات مختبرية مسجلة",
  "● Field simulation": "● محاكاة ميدانية",
  "Hardware: not connected": "الأجهزة: غير متصلة",
  "Local only · v2.0": "محلي فقط · v2.0",
  "Network overview": "نظرة عامة على الشبكة",
  "Overview": "نظرة عامة",
  "Digital Twin": "التوأم الرقمي",
  "Signal Analysis": "تحليل الإشارات",
  "AI Intelligence": "الذكاء الاصطناعي",
  "Sensor Nodes": "عقد الاستشعار",
  "Alerts & Events": "التنبيهات والأحداث",
  "Analytics & Reports": "التحليلات والتقارير",
  "Maintenance": "الصيانة",
  "Settings": "الإعدادات",
  "Water infrastructure monitoring / controlled lab prototype": "مراقبة البنية التحتية للمياه / نموذج مختبري مضبوطة تجاربه",
  "Physical test bench / controlled vibration study": "منصة اختبار فعلية / دراسة اهتزازات مضبوطة",
  "Conceptual field network / illustrative data only": "شبكة ميدانية تصورية / بيانات توضيحية فقط",
  "RAFID | Functional prototype • Controlled vibration classification • Real-world leak detection and location accuracy not established.": "رافد | نموذج أولي وظيفي • تصنيف اهتزازات مضبوطة • لم يُثبت كشف التسربات الفعلية أو دقة تحديد موقعها.",
  "RAFID | رافد — Local Digital Twin": "رافد | RAFID — التوأم الرقمي المحلي",
  "Near B · left": "بالقرب من B · اليسار",
  "Center": "المنتصف",
  "Near A · right": "بالقرب من A · اليمين",
  "Unclassified": "غير مصنف",
  "Recorded event": "الحدث المسجل",
  "Replay event": "إعادة عرض الحدث",
  "Next ›": "التالي ›",
  "Pause replay": "إيقاف العرض مؤقتًا",
  "Auto replay": "عرض تلقائي",
  "USB serial": "منفذ USB التسلسلي",
  "Connect / reconnect": "اتصال / إعادة اتصال",
  "Disconnect": "قطع الاتصال",
  "Waiting for hardware": "بانتظار الأجهزة",
  "SIMULATION ONLY": "محاكاة فقط",
  "Scenario": "السيناريو",
  "Run scenario": "تشغيل السيناريو",
  "Clear scenario": "مسح السيناريو",
  "Illustrative topology · no physical measurement": "شبكة توضيحية · دون قياسات فعلية",
  "Network segments": "مقاطع الشبكة",
  "Physical test span": "مقطع الاختبار الفعلي",
  "Illustrative network": "شبكة توضيحية",
  "Sensor nodes": "عقد الاستشعار",
  "Two acoustic channels": "قناتان صوتيتان",
  "Simulated nodes": "عقد محاكاة",
  "Events for review": "أحداث للمراجعة",
  "Current session · recent 30": "الجلسة الحالية · آخر 30 حدثًا",
  "Illustrative anomaly": "حدث غير اعتيادي توضيحي",
  "Lab classification": "التصنيف المختبري",
  "LOOCV · controlled lab dataset": "LOOCV · بيانات مختبرية مضبوطة",
  "Network digital twin": "التوأم الرقمي للشبكة",
  "HDPE bench · 27 cm sensor separation": "اختبار HDPE · مسافة 27 سم بين المستشعرين",
  "HDPE water distribution · conceptual deployment": "شبكة توزيع مياه HDPE · تصور مستقبلي",
  "LAB 01 / TEST SPAN": "مختبر 01 / مقطع الاختبار",
  "SECTOR 01 / NETWORK MAP": "قطاع 01 / خريطة الشبكة",
  "Interactive pipeline model; drag to rotate": "نموذج تفاعلي للأنابيب؛ اسحب للتدوير",
  "Zoom in": "تكبير",
  "Zoom out": "تصغير",
  "Reset view": "إعادة ضبط العرض",
  "Drag to rotate · select a sensor": "اسحب للتدوير · اختر مستشعرًا",
  "Top view · select a sensor": "منظر علوي · اختر مستشعرًا",
  "Pipeline": "خط الأنابيب",
  "Sensor node": "عقدة استشعار",
  "Predicted zone": "المنطقة المتوقعة",
  "Simulated event": "حدث محاكاة",
  "Zone display, not exact distance": "عرض المنطقة وليس المسافة الدقيقة",
  "Simulation only": "محاكاة فقط",
  "LAB GEOMETRY": "هندسة النموذج المختبري",
  "SIMULATION": "محاكاة",
  "No simulated event": "لا يوجد حدث محاكاة",
  "Vibration event": "حدث اهتزاز",
  "Burst rejected": "دفعة مرفوضة",
  "Awaiting event": "بانتظار حدث",
  "Run a simulation scenario": "شغّل سيناريو محاكاة",
  "No received or replayed samples": "لا توجد عينات مستقبلة أو معاد عرضها",
  "SIMULATED": "محاكاة",
  "REVIEW REQUIRED": "تتطلب المراجعة",
  "WAITING": "انتظار",
  "Event details": "تفاصيل الحدث",
  "SIMULATED EVENT": "حدث محاكاة",
  "CONTROLLED LAB EVENT": "حدث مختبري مضبوط",
  "Estimated zone": "المنطقة المقدرة",
  "Method": "الطريقة",
  "Illustrative only": "توضيحي فقط",
  "Energy ratio · LogReg": "نسبة الطاقة · الانحدار اللوجستي",
  "Timing + energy · SVC": "التوقيت والطاقة · SVC",
  "Class score": "درجة التصنيف",
  "Not applicable": "لا ينطبق",
  "Source": "المصدر",
  "Quality": "الجودة",
  "Not assessed": "غير مقيّم",
  "Event status": "حالة الحدث",
  "Not a measured event": "ليس حدثًا مقاسًا فعليًا",
  "Reviewed locally": "تمت المراجعة محليًا",
  "Awaiting review": "بانتظار المراجعة",
  "Waiting": "انتظار",
  "Recommended action": "الإجراء المقترح",
  "Field verification would be required. This is a simulated scenario.": "يلزم التحقق الميداني. هذا سيناريو محاكاة فقط.",
  "Replay a recording or connect the ESP32. No confirmed leak.": "أعد عرض تسجيل أو صِل ESP32. لا يوجد تسرب مؤكد.",
  "Inspect the vibration source; leak not confirmed.": "افحص مصدر الاهتزاز؛ لم يتأكد وجود تسرب.",
  "Check sensor signal quality.": "تحقق من جودة إشارة المستشعر.",
  "Acoustic signal analysis": "تحليل الإشارات الصوتية",
  "ADC counts · acquired/replayed samples": "وحدات ADC · عينات ملتقطة أو معاد عرضها",
  "No measured signal in field simulation": "لا توجد إشارة مقاسة في المحاكاة الميدانية",
  "DC removed": "بعد إزالة المركبة المستمرة DC",
  "Raw ADC": "عينات ADC الخام",
  "Acoustic waveforms for channels A and B": "الموجات الصوتية للقناتين A وB",
  "Channel A": "القناة A",
  "Channel B": "القناة B",
  "Awaiting recorded or live samples": "بانتظار عينات مسجلة أو مباشرة",
  "AI model validation": "تقييم نموذج الذكاء الاصطناعي",
  "RECORDED LAB RESULTS · 27 cm sensor span": "نتائج مختبرية مسجلة · مسافة 27 سم",
  "LOOCV accuracy": "دقة LOOCV",
  "Logistic Regression": "الانحدار اللوجستي",
  "Calibrated energy ratio": "نسبة الطاقة المعايرة",
  "Support Vector Classifier (RBF)": "مصنف متجهات الدعم (RBF)",
  "Hybrid timing and energy features": "خصائص هجينة للتوقيت والطاقة",
  "Loading lab report": "جارٍ تحميل التقرير المختبري",
  "Controlled vibration classification only. No independent field validation.": "تصنيف اهتزازات مضبوطة فقط. لم يتم تحقق ميداني مستقل.",
  "LAB REPORT": "تقرير المختبر",
  "Sensor health": "حالة المستشعرات",
  "Physical ADC channels": "قنوات ADC الفعلية",
  "Simulated deployment": "نشر محاكى",
  "No reading": "لا توجد قراءة",
  "Connection": "الاتصال",
  "Replay / no hardware": "إعادة عرض / دون أجهزة",
  "CRC errors": "أخطاء CRC",
  "Illustrative": "توضيحي",
  "Localization inference": "استدلال تحديد المنطقة",
  "Per-event model scores · not leak probabilities": "درجات النموذج لكل حدث · ليست احتمالات تسرب",
  "Inference basis": "أساس الاستدلال",
  "Score review threshold": "حد المراجعة لدرجة التصنيف",
  "Display fraction": "النسبة المستخدمة للعرض",
  "Recorded ground truth": "الموقع المرجعي المسجل",
  "Not available for live": "غير متاح للبيانات المباشرة",
  "Physical distance": "المسافة الفعلية",
  "Not calibrated": "غير معايرة",
  "No lab prediction in this view.": "لا يوجد توقع مختبري في هذا العرض.",
  "Signal features": "خصائص الإشارة",
  "Energy-based analysis · timing is diagnostic": "تحليل قائم على الطاقة · التوقيت للتشخيص",
  "Hybrid analysis · timing contributes to classification": "تحليل هجين · التوقيت يساهم في التصنيف",
  "Energy A (counts²)": "طاقة A (وحدات ADC²)",
  "Energy B (counts²)": "طاقة B (وحدات ADC²)",
  "Cross-correlation lag (samples)": "إزاحة الارتباط المتبادل (عينات)",
  "Lag (µs)": "الإزاحة (ميكروثانية)",
  "FFT": "FFT",
  "Not implemented in current backend": "غير مطبق في الخادم الحالي",
  "Pressure": "الضغط",
  "Not available": "غير متاح",
  "Timing used for prediction": "استخدام التوقيت في التنبؤ",
  "No": "لا",
  "Yes": "نعم",
  "No timing measurement.": "لا توجد قياسات توقيت.",
  "np.correlate(A,B) lag; interleaved channel skew not compensated; diagnostic only": "إزاحة np.correlate(A,B)؛ لم يعوض فرق توقيت أخذ عينات القناتين؛ للتشخيص فقط",
  "Filter": "تصفية",
  "All events": "جميع الأحداث",
  "Export history CSV": "تصدير السجل CSV",
  "Export latest JSON": "تصدير أحدث حدث JSON",
  "Processed UTC": "وقت المعالجة UTC",
  "Event": "الحدث",
  "Zone": "المنطقة",
  "Score": "الدرجة",
  "Review": "المراجعة",
  "Undo review": "إلغاء المراجعة",
  "Mark reviewed": "تحديد كتمت المراجعة",
  "No matching lab events. Simulation is excluded from the history.": "لا توجد أحداث مختبرية مطابقة. المحاكاة مستبعدة من السجل.",
  "Model scope": "نطاق النموذج",
  "Validation report": "تقرير التقييم",
  "Model": "النموذج",
  "Feature mode": "نمط الخصائص",
  "Cross-validation": "التحقق المتقاطع",
  "Calibration gain B → A": "معامل معايرة B → A",
  "Independent test": "اختبار مستقل",
  "Not validated": "لم يتم التحقق",
  "Field leak detection": "كشف التسرب الميداني",
  "Acquisition configuration": "إعدادات التقاط الإشارات",
  "ESP32 original firmware": "البرنامج الثابت الأصلي ESP32",
  "GPIO 32 · right": "GPIO 32 · اليمين",
  "GPIO 35 · left": "GPIO 35 · اليسار",
  "Sample rate": "معدل أخذ العينات",
  "20 kHz per channel (configured)": "20 كيلوهرتز لكل قناة (إعداد)",
  "Burst": "دفعة العينات",
  "512 pairs · 25.6 ms": "512 زوجًا · 25.6 مللي ثانية",
  "921600 baud": "921600 بود",
  "DMA read errors": "أخطاء قراءة DMA",
  "CRC verified": "تم التحقق من CRC",
  "Alerts & events": "التنبيهات والأحداث",
  "Current source · recent 30 lab events": "المصدر الحالي · آخر 30 حدثًا مختبريًا",
  "Session statistics": "إحصائيات الجلسة",
  "Accepted / rejected since source selection": "المقبولة والمرفوضة منذ اختيار المصدر",
  "Accepted bursts": "دفعات مقبولة",
  "Rejected bursts": "دفعات مرفوضة",
  "Recorded dataset": "مجموعة البيانات المسجلة",
  "Current source": "المصدر الحالي",
  "Data export": "تصدير البيانات",
  "Current source · no mixed datasets": "المصدر الحالي · دون خلط البيانات",
  "Review queue": "قائمة انتظار المراجعة",
  "Local demonstration only · not a work order system": "عرض محلي فقط · ليس نظام أوامر عمل",
  "Inspect the source of the vibration before maintenance. Marking reviewed is a temporary UI note; it is not proof of a leak or repair.": "افحص مصدر الاهتزاز قبل الصيانة. علامة المراجعة ملاحظة مؤقتة في الواجهة، وليست إثباتًا لتسرب أو إصلاح.",
  "Configuration": "الإعدادات التقنية",
  "Local backend": "الخادم المحلي",
  "Transport": "بروتوكول الاتصال",
  "Live acquisition": "التقاط مباشر",
  "Current connection": "الاتصال الحالي",
  "Backend endpoint": "عنوان الخادم",
  "Storage": "التخزين",
  "Session history in memory": "سجل الجلسة في الذاكرة",
  "Review notes": "ملاحظات المراجعة",
  "Browser session only": "جلسة المتصفح فقط",
  "Data provenance": "مصدر البيانات",
  "Strict source distinction": "فصل واضح بين المصادر",
  "Recorded replay: original lab sensor samples, inference recomputed. Live: received ESP32 burst. Simulation: conceptual field network without physical measurements. No cloud or account required.": "إعادة العرض: عينات المختبر الأصلية مع إعادة حساب الاستدلال. المباشر: دفعات ESP32 المستقبلة. المحاكاة: شبكة ميدانية تصورية دون قياسات فعلية. لا حاجة إلى سحابة أو حساب.",
  "Export latest event JSON": "تصدير أحدث حدث JSON",
  "Interface language": "لغة الواجهة",
  "Display preferences": "تفضيلات العرض",
  "Language": "اللغة",
  "Choose the display language. Your selection is saved on this browser.": "اختر لغة العرض. يتم حفظ اختيارك في هذا المتصفح.",
  "No measured signal to display": "لا توجد إشارة مقاسة للعرض",
  "Sensor A": "المستشعر A",
  "Sensor B": "المستشعر B",
  "27 cm physical span · zone marker only": "مقطع فعلي 27 سم · مؤشر المنطقة فقط",
  "Invalid state update": "تحديث الحالة غير صالح",
  "waiting": "انتظار",
  "disconnected": "غير متصل",
  "connected": "متصل",
  "connecting": "جارٍ الاتصال",
  "error": "خطأ",
  "ok": "سليم",
  "dc_not_ready": "معايرة DC غير جاهزة",
  "recorded_replay": "إعادة عرض المختبر",
  "live": "مباشر",
  "simulation": "محاكاة",
  "recomputed_leave_one_out": "إعادة حساب LOOCV",
  "live_inference_full_lab_training": "استدلال مباشر بتدريب كامل على بيانات المختبر",
  "true": "نعم",
  "false": "لا"
};
let uiLanguage = "en";
try { if(localStorage.getItem("rafid.ui.language")==="ar") uiLanguage="ar"; } catch(e) {}
const translatedNodes = new WeakMap();
const translatedAttrs = new WeakMap();
const rafidArFolded = new Map(Object.entries(RAFID_AR).map(([k,v])=>[k.toLowerCase(),v]));
function tr(value) {
  if(uiLanguage!=="ar" || typeof value!=="string")return value;
  const s=value.trim().replace(/\s+/g," ");
  if(!s)return value;
  let result=RAFID_AR[s] ?? rafidArFolded.get(s.toLowerCase());
  if(result===undefined){
    const patterns=[
      [/^(\d+) recorded events · original samples, replayed now$/,m=>m[1]+" حدثًا مسجلًا · عينات أصلية يعاد عرضها الآن"],
      [/^Anomaly on (P-0\d+)$/,m=>"حدث غير اعتيادي على "+m[1]],
      [/^Segment (P-0\d+)$/,m=>"المقطع "+m[1]],
      [/^(P-0\d+) · illustrative$/,m=>m[1]+" · توضيحي"],
      [/^(P-0\d+) · simulation$/,m=>m[1]+" · محاكاة"],
      [/^(.+?) · (Near B · left|Center|Near A · right|Unclassified)$/,m=>m[1]+" · "+tr(m[2])],
      [/^(\d+(?:[.,]\d+)?) kHz nominal · (\d+) pairs$/,m=>m[1]+" كيلوهرتز اسمي · "+m[2]+" زوجًا"],
      [/^(\d+) events · 3 zones · 20 per zone$/,m=>m[1]+" حدثًا · 3 مناطق · 20 لكل منطقة"],
      [/^Macro F1 (.+)$/,m=>"‏Macro F1 "+m[1]],
      [/^● Sensor ([AB]) · GPIO (\d+)$/,m=>"● المستشعر "+m[1]+" · GPIO "+m[2]],
      [/^● Node (N-0\d+)$/,m=>"● العقدة "+m[1]],
      [/^([\d.,]+) RMS counts$/,m=>m[1]+" قيمة RMS بوحدات ADC"],
      [/^Sensor ([AB]) peak \(ADC counts\)$/,m=>"ذروة المستشعر "+m[1]+" (وحدات ADC)"],
      [/^Sensor ([AB]) clipped samples$/,m=>"عينات المستشعر "+m[1]+" المشبعة"],
      [/^Sensor ([AB]) · RMS (.+) ADC counts$/,m=>"المستشعر "+m[1]+" · RMS "+m[2]+" وحدة ADC"],
      [/^Sensor ([AB]) · no reading$/,m=>"المستشعر "+m[1]+" · دون قراءة"],
      [/^Selected (N-0\d+) · simulated node$/,m=>"تم اختيار "+m[1]+" · عقدة محاكاة"],
      [/^USB: (.+)$/,m=>"USB: "+tr(m[1])],
      [/^Source change failed: (.*)$/,m=>"تعذّر تغيير المصدر: "+m[1]],
      [/^Replay failed: (.*)$/,m=>"تعذّرت إعادة العرض: "+m[1]],
      [/^Backend unavailable: (.*)$/,m=>"الخادم غير متاح: "+m[1]]
    ];
    for(const [re,fn] of patterns){const m=s.match(re);if(m){result=fn(m);break}}
  }
  return result===undefined?value:result;
}
function localize(root=document.body){
  if(!root)return;
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
  let node;
  while((node=walker.nextNode())){
    if(node.parentElement?.closest("script,style,textarea,code"))continue;
    let memo=translatedNodes.get(node);
    if(!memo || node.data!==memo.last)memo={source:node.data,last:node.data};
    const next=tr(memo.source);
    if(node.data!==next)node.data=next;
    memo.last=next;translatedNodes.set(node,memo);
  }
  for(const el of [root,...root.querySelectorAll("[aria-label],[title]")]){
    for(const k of ["aria-label","title"]){
      if(!el.hasAttribute?.(k))continue;
      const saved=translatedAttrs.get(el)||{};
      let m=saved[k];const current=el.getAttribute(k);
      if(!m||m.last!==current)m={source:current,last:current};
      const next=tr(m.source);if(next!==current)el.setAttribute(k,next);
      m.last=next;saved[k]=m;translatedAttrs.set(el,saved);
    }
  }
}
const setDocumentLocale=()=>{
  document.documentElement.lang=uiLanguage;
  document.documentElement.dir=uiLanguage==="ar"?"rtl":"ltr";
  document.title=tr("RAFID | رافد — Local Digital Twin");
};
function changeLanguage(next){
  if(next!=="ar"&&next!=="en")return;
  uiLanguage=next;
  try{localStorage.setItem("rafid.ui.language",next)}catch(e){}
  setDocumentLocale();
  refresh();
}
setDocumentLocale();

const $=id=>document.getElementById(id);
const esc=v=>String(v??"—").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
const fmt=(v,d=1)=>typeof v==="number"&&Number.isFinite(v)?v.toLocaleString("en-US",{maximumFractionDigits:d}):"—";
const pct=v=>v==null?"—":(v*100).toFixed(1)+"%";
const zones={near_B_left:"Near B · left",center:"Center",near_A_right:"Near A · right"};
const zone=v=>zones[v]||"Unclassified";
const labels={recorded_replay:"Recorded lab replay",live:"Live USB sensing",simulation:"Field simulation"};
const pages=[["overview","Overview","◉"],["twin","Digital Twin","◇"],["signals","Signal Analysis","∿"],["ai","AI Intelligence","✧"],["nodes","Sensor Nodes","●"],["alerts","Alerts & Events","◈"],["analytics","Analytics & Reports","▥"],["maintenance","Maintenance","⚙"],["settings","Settings","⎔"]];
let mode="recorded_replay",page="overview",state=null,report=null,recordings=[],recordIndex=0,port="COM3",busy=false,socket=null,wsOnline=false,playTimer=null,raw=false,scenario=2,simEvent=null,filter="all",reviewed=new Set(),camera={yaw:-0.65,pitch:0.60,zoom:1,view:"3D"},selectedNode=null;
let requestEpoch=0, lastRevision=-1;
const event=()=>mode==="simulation"?null:(state?.mode===mode?state.latest_event:null);
const pred=()=>event()?.prediction;
const history=()=>mode==="simulation"?[]:(state?.mode===mode?state.recent_events||[]:[]);
const counts=()=>state?.mode===mode?state.session_counts:{accepted:0,rejected:0};
const lab=()=>mode!=="simulation";
function notice(msg){$("notice").hidden=!msg;$("notice").textContent=msg||"";localize($("notice"))}
async function api(path,options={}){const r=await fetch(path,{...options,headers:{"Content-Type":"application/json",...(options.headers||{})}});if(!r.ok)throw Error((await r.text()).slice(0,200));return r.json()}
function adopt(s){if(s.mode!==mode||s.revision<=lastRevision)return;lastRevision=s.revision;state=s;refresh()}
function stopPlay(){if(playTimer){clearInterval(playTimer);playTimer=null} }
async function changeMode(next){if(busy)return;stopPlay();busy=true;let old=mode;requestEpoch++;notice("");renderControls();try{const target=next==="simulation"?"recorded_replay":next;const s=await api("/api/mode",{method:"POST",body:JSON.stringify({mode:target,port})});mode=next;lastRevision=-1;state=s;selectedNode=null;reviewed.clear();simEvent=null;if(next==="simulation")simEvent={segment:scenario,time:new Date().toISOString()};camera={yaw:-0.65,pitch:0.60,zoom:1,view:"3D"};}catch(e){mode=old;notice("Source change failed: "+e.message)}finally{busy=false;refresh()}}
async function replay(index){if(busy||mode!=="recorded_replay"||!recordings.length)return;busy=true;let epoch=requestEpoch;recordIndex=(index+recordings.length)%recordings.length;renderControls();try{await api("/api/replay/"+recordings[recordIndex].index,{method:"POST"});let s=await api("/api/state");if(epoch===requestEpoch)adopt(s);notice("")}catch(e){notice("Replay failed: "+e.message);stopPlay()}finally{busy=false;$("source").disabled=false;renderControls()}}
function connectWS(){const url=(location.protocol==="https:"?"wss":"ws")+"://"+location.host+"/ws";socket=new WebSocket(url);socket.onopen=()=>{wsOnline=true;refresh()};socket.onmessage=e=>{try{if(!busy&&mode!=="simulation")adopt(JSON.parse(e.data));else if(!busy&&mode==="simulation"){/* simulation never reads hardware events */}}catch(err){notice("Invalid state update")}};socket.onclose=()=>{wsOnline=false;refresh();setTimeout(connectWS,1500)};socket.onerror=()=>socket.close()}
function refresh(){ $("source").value=mode;$("source").disabled=busy;$("linkStatus").textContent=wsOnline?"● API connected":"● API offline";$("linkStatus").className="badge "+(wsOnline?"green":"amber");$("sourceBadge").textContent=labels[mode].toUpperCase();$("sourceBadge").className="badge "+(mode==="simulation"?"amber":"green");$("hardware").textContent=mode==="live"?"USB: "+(state?.connection?.state||"waiting"):"Hardware: not connected";$("subtitle").textContent=lab()?"Physical test bench / controlled vibration study":"Conceptual field network / illustrative data only";renderControls();render();localize(document.body)}
function renderControls(){let c=$("controls");if(mode==="recorded_replay")c.innerHTML='<span>Recorded event</span><select id="recordSelect" aria-label="Recorded event" '+(busy?"disabled":"")+'>'+recordings.map((r,i)=>'<option value="'+i+'" '+(i===recordIndex?"selected":"")+'>'+esc(r.recorded_event_id)+" · "+esc(zone(r.ground_truth_zone))+'</option>').join("")+'</select><button id="prev" '+(busy?"disabled":"")+'>‹</button><button class="primary" id="replay" '+(busy?"disabled":"")+'>Replay event</button><button id="next" '+(busy?"disabled":"")+'>Next ›</button><button id="auto">'+(playTimer?"Pause replay":"Auto replay")+'</button><span class="muted">'+recordings.length+' recorded events · original samples, replayed now</span>';
else if(mode==="live")c.innerHTML='<label for="port">USB serial</label><input id="port" value="'+esc(port)+'" placeholder="COM3"><button class="primary" id="connect" '+(busy?"disabled":"")+'>Connect / reconnect</button><button id="disconnect" '+(busy?"disabled":"")+'>Disconnect</button><span>'+esc(state?.connection?.detail||"Waiting for hardware")+'</span>';
else c.innerHTML='<span class="amber">SIMULATION ONLY</span><label for="scenario">Scenario</label><select id="scenario">'+[1,2,3,4,5,6].map(i=>'<option value="'+i+'" '+(i===scenario?"selected":"")+'>Anomaly on P-0'+i+'</option>').join("")+'</select><button class="primary" id="simulate">Run scenario</button><button id="clearSim">Clear scenario</button><span>Illustrative topology · no physical measurement</span>';
if($("recordSelect")){$("recordSelect").onchange=e=>{recordIndex=+e.target.value};$("prev").onclick=()=>replay(recordIndex-1);$("next").onclick=()=>replay(recordIndex+1);$("replay").onclick=()=>replay(recordIndex);$("auto").onclick=()=>{if(playTimer)stopPlay();else{replay(recordIndex);playTimer=setInterval(()=>replay(recordIndex+1),2200)}renderControls()}}
if($("port")){$("port").oninput=e=>port=e.target.value;$("connect").onclick=()=>changeMode("live");$("disconnect").onclick=()=>changeMode("recorded_replay")}
if($("scenario")){$("scenario").onchange=e=>scenario=+e.target.value;$("simulate").onclick=()=>{simEvent={segment:scenario,time:new Date().toISOString()};render()};$("clearSim").onclick=()=>{simEvent=null;render()}}
localize(c);
}
const badge=(text,cls="")=>'<span class="badge '+cls+'">'+esc(text)+'</span>';
const kv=(k,v)=>'<div class="kv"><span>'+esc(k)+'</span><span>'+esc(v)+'</span></div>';
const panel=(title,sub,body,tag="",cls="")=>'<article class="panel '+cls+'"><div class="panel-head"><div><h2>'+esc(title)+'</h2><p class="sub">'+esc(sub)+'</p></div>'+tag+'</div>'+body+'</article>';
const stat=(label,value,desc)=>'<article class="stat"><div class="label">'+esc(label)+'</div><strong>'+esc(value)+'</strong><small>'+esc(desc)+'</small></article>';
function stats(){return '<div class="stats">'+stat("Network segments",lab()?"01":"06",lab()?"Physical test span":"Illustrative network")+stat("Sensor nodes",lab()?"02":"06",lab()?"Two acoustic channels":"Simulated nodes")+stat("Events for review",lab()?history().filter(x=>!reviewed.has(x.event_id)).length:(simEvent?1:0),lab()?"Current session · recent 30":"Illustrative anomaly")+stat("Lab classification",report?pct(report.loocv_accuracy):"—","LOOCV · controlled lab dataset")+'</div>'}
function twin(big=false){return panel("Network digital twin",lab()?"HDPE bench · 27 cm sensor separation":"HDPE water distribution · conceptual deployment",'<div class="twin-stage '+(big?"large-twin":"")+'"><div class="stage-label">'+(lab()?"LAB 01 / TEST SPAN":"SECTOR 01 / NETWORK MAP")+'</div><canvas id="twinCanvas" aria-label="Interactive pipeline model; drag to rotate"></canvas><div class="twin-controls"><button data-view="2D">2D</button><button data-view="3D">3D</button><button id="zoomIn" aria-label="Zoom in">+</button><button id="zoomOut" aria-label="Zoom out">−</button><button id="resetCamera" aria-label="Reset view">↺</button></div><div class="stage-note" id="stageNote">Drag to rotate · select a sensor</div></div><div class="legend"><span><i class="dot cyan"></i>Pipeline</span><span><i class="dot green"></i>Sensor node</span><span><i class="dot red"></i>'+ (lab()?"Predicted zone":"Simulated event")+'</span><span><i class="dot amber"></i>'+ (lab()?"Zone display, not exact distance":"Simulation only")+'</span></div>',badge(lab()?"LAB GEOMETRY":"SIMULATION",lab()?"green":"amber"))}
function modelName(v){return v==="SVC_RBF_cal"?"Support Vector Classifier (RBF)":v==="LogReg_C2.0_bal"?"Logistic Regression":v||"—"}
function featureName(v){return v==="onset_time_hybrid"?"Hybrid timing and energy features":v==="energy_cal_ratio_only"?"Calibrated energy ratio":v||"—"}
function predictionMethod(p){return p?.feature_mode==="onset_time_hybrid"&&p?.model==="SVC_RBF_cal"?"Timing + energy · SVC":p?.feature_mode==="energy_cal_ratio_only"&&p?.model==="LogReg_C2.0_bal"?"Energy ratio · LogReg":p?.model||"—"}
function details(){let e=event(),p=pred();let sim=!lab();let title=sim?(simEvent?"Illustrative anomaly":"No simulated event"):e?e.quality.accepted?"Vibration event":"Burst rejected":"Awaiting event";let sub=sim?(simEvent?"Segment P-0"+simEvent.segment:"Run a simulation scenario"):e?(e.recorded_event_id||e.event_id.slice(0,8)):"No received or replayed samples";let b=badge(sim?"SIMULATED":e?"REVIEW REQUIRED":"WAITING",sim?"amber":e?"red":"");return panel("Event details",sim?"SIMULATED EVENT":"CONTROLLED LAB EVENT",b+'<h3 class="event-name '+((sim&&simEvent)||(e)?"red":"cyan")+'">'+esc(title)+'</h3><p class="sub">'+esc(sub)+'</p><div style="margin-top:12px">'+kv("Estimated zone",sim?(simEvent?"P-0"+simEvent.segment+" · illustrative":"—"):p?.zone?zone(p.zone):"—")+kv("Method",sim?"Illustrative only":p?predictionMethod(p):"—")+kv("Class score",sim?"Not applicable":pct(p?.max_class_score))+kv("Source",labels[mode])+kv("Quality",sim?"Not assessed":e?e.quality.reason:"—")+kv("Event status",sim?"Not a measured event":e?reviewed.has(e.event_id)?"Reviewed locally":"Awaiting review":"Waiting")+'</div><div class="actionbox"><strong>Recommended action</strong>'+esc(sim?"Field verification would be required. This is a simulated scenario.":e?.alert?.action||"Replay a recording or connect the ESP32. No confirmed leak.")+'</div>')}
function wave(big=false){return panel("Acoustic signal analysis",lab()?"ADC counts · acquired/replayed samples":"No measured signal in field simulation",'<div class="actions" style="margin-bottom:8px"><button id="dcWave" class="'+(!raw?"on":"")+'">DC removed</button><button id="rawWave" class="'+(raw?"on":"")+'">Raw ADC</button></div><div class="'+(big?"large-wave":"")+'"><canvas id="waveCanvas" class="wave" aria-label="Acoustic waveforms for channels A and B"></canvas></div><div class="legend"><span><i class="dot cyan"></i>Channel A</span><span><i class="dot green"></i>Channel B</span><span>'+ (event()?fmt(event().acquisition.sample_rate_hz/1000)+" kHz nominal · "+event().acquisition.n_pairs+" pairs":"Awaiting recorded or live samples")+'</span></div>')}
function modelCard(){return panel("AI model validation","RECORDED LAB RESULTS · 27 cm sensor span",'<div class="model-head"><div><div class="model-metric">'+(report?fmt(report.loocv_accuracy*100,0)+"%":"—")+'</div><small>LOOCV accuracy</small></div><div><h3>'+esc(modelName(report?.model))+'</h3><p class="sub">'+esc(featureName(report?.feature_mode))+'</p><p class="green sub">Macro F1 '+fmt(report?.macro_f1,2)+'</p></div></div><hr><p class="note">'+(report?report.accepted_events+" events · 3 zones · 20 per zone":"Loading lab report")+'</p><p class="note">Controlled vibration classification only. No independent field validation.</p>',badge("LAB REPORT","green"))}
function sensorsCard(){let e=event();return panel("Sensor health",lab()?"Physical ADC channels":"Simulated deployment",lab()?["A","B"].map((s,i)=>kv("● Sensor "+s+" · GPIO "+(i?35:32),e?.sensors?.[s]?fmt(e.sensors[s].rms_dc_counts)+" RMS counts":"No reading")).join("")+kv("Connection",mode==="live"?(state?.connection?.state||"waiting"):"Replay / no hardware")+kv("CRC errors",mode==="live"?state?.connection?.crc_errors:"—"):Array.from({length:6},(_,i)=>kv("● Node N-0"+(i+1),"Illustrative")).join(""))}
function probabilities(){let p=pred();return panel("Localization inference","Per-event model scores · not leak probabilities",p?.zone_probabilities?Object.keys(zones).map(k=>'<div class="prob"><div class="probtop"><span>'+esc(zones[k])+'</span><span>'+pct(p.zone_probabilities[k])+'</span></div><div class="track"><i style="width:'+Math.max(0,Math.min(100,p.zone_probabilities[k]*100))+'%"></i></div></div>').join("")+kv("Predicted zone",zone(p.zone))+kv("Inference basis",p.basis)+kv("Score review threshold",pct(p.score_review_threshold))+kv("Display fraction",fmt(p.position_fraction_for_display,2))+kv("Recorded ground truth",p.ground_truth_zone?zone(p.ground_truth_zone):"Not available for live")+kv("Physical distance","Not calibrated"):'<div class="empty">No lab prediction in this view.</div>')}
function signalDetails(){let e=event(),a=e?.analysis;return panel("Signal features",a?.timing_used_for_prediction?"Hybrid analysis · timing contributes to classification":"Energy-based analysis · timing is diagnostic",kv("Energy A (counts²)",fmt(a?.energy_a_counts_squared,0))+kv("Energy B (counts²)",fmt(a?.energy_b_counts_squared,0))+kv("Cross-correlation lag (samples)",fmt(a?.xcorr_lag_samples_ab,0))+kv("Lag (µs)",fmt(a?.xcorr_lag_us_ab,0))+kv("FFT","Not implemented in current backend")+kv("Pressure","Not available")+kv("Timing used for prediction",a?.timing_used_for_prediction==null?"—":a.timing_used_for_prediction?"Yes":"No")+ '<p class="note">'+esc(a?.timing_note||"No timing measurement.")+'</p>')}
function eventTable(){let rows=history().filter(e=>filter==="all"||filter==="reviewed"&&reviewed.has(e.event_id)||filter==="pending"&&!reviewed.has(e.event_id));return '<div class="actions"><label for="eventFilter">Filter</label><select id="eventFilter"><option value="all">All events</option><option value="pending">Awaiting review</option><option value="reviewed">Reviewed locally</option></select><button id="exportCSV">Export history CSV</button><button id="exportJSON">Export latest JSON</button></div><div class="table-wrap"><table><thead><tr><th>Processed UTC</th><th>Event</th><th>Source</th><th>Zone</th><th>Score</th><th>Review</th></tr></thead><tbody>'+rows.map(e=>'<tr><td>'+esc(e.processed_at_utc)+'</td><td>'+esc(e.recorded_event_id||e.event_id.slice(0,8))+'</td><td>'+esc(labels[e.source])+'</td><td>'+esc(zone(e.prediction?.zone))+'</td><td>'+pct(e.prediction?.max_class_score)+'</td><td><button class="reviewBtn" data-event="'+esc(e.event_id)+'">'+(reviewed.has(e.event_id)?"Undo review":"Mark reviewed")+'</button></td></tr>').join("")+'</tbody></table>'+(!rows.length?'<div class="empty">No matching lab events. Simulation is excluded from the history.</div>':'')+'</div>'}
function render(){const p=$("content");let out="";switch(page){
case "overview":out=stats()+'<div class="row-main">'+twin()+details()+'</div><div class="row-bottom">'+wave()+modelCard()+sensorsCard()+'</div>';break;
case "twin":out='<div class="row-main">'+twin(true)+details()+'</div>';break;
case "signals":out='<div class="wide">'+wave(true)+'</div><div class="twocol">'+signalDetails()+sensorsCard()+'</div>';break;
case "ai":out='<div class="twocol">'+modelCard()+probabilities()+'</div><div class="wide" style="margin-top:14px">'+panel("Model scope","Validation report",kv("Model",report?.model)+kv("Feature mode",report?.feature_mode)+kv("Cross-validation",pct(report?.rskf_mean_accuracy))+kv("Calibration gain B → A",fmt(report?.gain_b_to_a,3))+kv("Independent test","Not validated")+kv("Field leak detection","Not validated"))+'</div>';break;
case "nodes":out='<div class="twocol">'+sensorsCard()+panel("Acquisition configuration","ESP32 original firmware",kv("Channel A","GPIO 32 · right")+kv("Channel B","GPIO 35 · left")+kv("Sample rate","20 kHz per channel (configured)")+kv("Burst","512 pairs · 25.6 ms")+kv("USB serial","921600 baud")+kv("DMA read errors",fmt(event()?.quality?.dma_read_errors_reported,0))+kv("CRC verified",event()?.quality?.crc16_verified==null?"—":String(event().quality.crc16_verified))+["A","B"].map(k=>kv("Sensor "+k+" peak (ADC counts)",fmt(event()?.sensors?.[k]?.adc_peak_counts,0))+kv("Sensor "+k+" clipped samples",fmt(event()?.sensors?.[k]?.clip_count,0))).join(""))+'</div>';break;
case "alerts":out=panel("Alerts & events","Current source · recent 30 lab events",eventTable());break;
case "analytics":out=stats()+'<div class="twocol wide">'+modelCard()+panel("Session statistics","Accepted / rejected since source selection",kv("Accepted bursts",lab()?counts()?.accepted:"—")+kv("Rejected bursts",lab()?counts()?.rejected:"—")+kv("Recorded dataset",report?.accepted_events)+kv("Current source",labels[mode]))+'</div>'+panel("Data export","Current source · no mixed datasets",eventTable());break;
case "maintenance":out=panel("Review queue","Local demonstration only · not a work order system",'<p class="note">Inspect the source of the vibration before maintenance. Marking reviewed is a temporary UI note; it is not proof of a leak or repair.</p>'+eventTable());break;
case "settings":out='<div class="wide language-settings">'+panel("Interface language","Display preferences",'<div class="actions"><label for="uiLanguage">Language</label><select id="uiLanguage" dir="ltr"><option value="en">English</option><option value="ar">العربية</option></select></div><p class="note">Choose the display language. Your selection is saved on this browser.</p>')+'</div><div class="twocol">'+panel("Configuration","Local backend",kv("Transport","REST + WebSocket")+kv("Live acquisition","USB serial")+kv("Current source",labels[mode])+kv("Current connection",state?.connection?.state)+kv("Backend endpoint",location.origin)+kv("Storage","Session history in memory")+kv("Review notes","Browser session only"))+panel("Data provenance","Strict source distinction",'<p class="note">Recorded replay: original lab sensor samples, inference recomputed. Live: received ESP32 burst. Simulation: conceptual field network without physical measurements. No cloud or account required.</p><button id="exportJSON">Export latest event JSON</button>')+'</div>';break;
}
p.innerHTML=out;document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("active",b.dataset.page===page));$("title").textContent=page==="overview"?"Network overview":pages.find(x=>x[0]===page)[1];bind();localize(p);localize($("title"));localize($("nav"));
}
function download(name,data,type){const blob=new Blob([data],{type});let a=document.createElement("a"),u=URL.createObjectURL(blob);a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
function bind(){if($("uiLanguage")){$("uiLanguage").value=uiLanguage;$("uiLanguage").onchange=e=>changeLanguage(e.target.value)}if($("twinCanvas"))bindTwin();if($("waveCanvas")){drawWave();$("dcWave").onclick=()=>{raw=false;render()};$("rawWave").onclick=()=>{raw=true;render()}}
if($("eventFilter")){$("eventFilter").value=filter;$("eventFilter").onchange=e=>{filter=e.target.value;render()}}document.querySelectorAll(".reviewBtn").forEach(b=>b.onclick=()=>{let id=b.dataset.event;if(reviewed.has(id))reviewed.delete(id);else reviewed.add(id);render()});
if($("exportJSON")){$("exportJSON").disabled=!event();$("exportJSON").onclick=()=>{if(event())download("rafid_"+event().event_id+".json",JSON.stringify(event(),null,2),"application/json")}}
if($("exportCSV")){$("exportCSV").disabled=!history().length;$("exportCSV").onclick=()=>{const quote=v=>'"'+String(v??"").replaceAll('"','""')+'"';let rows=[["event_id","source","processed_at_utc","recorded_event_id","zone","class_score","reviewed_locally"],...history().map(e=>[e.event_id,e.source,e.processed_at_utc,e.recorded_event_id,e.prediction?.zone,e.prediction?.max_class_score,reviewed.has(e.event_id)])];download("rafid_"+mode+"_events.csv",rows.map(r=>r.map(quote).join(",")).join("\n"),"text/csv")}}
}
function canvasContext(canvas){let rect=canvas.getBoundingClientRect(),w=rect.width,h=rect.height,d=Math.min(window.devicePixelRatio||1,2);if(!w||!h)return null;canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);let ctx=canvas.getContext("2d");ctx.setTransform(d,0,0,d,0,0);return {ctx,w,h}}
function drawWave(){let el=$("waveCanvas");if(!el)return;let c=canvasContext(el);if(!c)return;let {ctx,w,h}=c;let left=43,right=w-12,top=13,bottom=h-24;let e=event(),a=e?.signals?.[raw?"raw_a":"dc_removed_a"],b=e?.signals?.[raw?"raw_b":"dc_removed_b"],times=e?.signals?.time_ms;let max=1,min=-1;if(a?.length&&b?.length){if(raw){min=0;max=Math.max(4095,...a,...b)}else{max=Math.max(1,...a.map(Math.abs),...b.map(Math.abs));min=-max}}ctx.font="10px Segoe UI";ctx.textBaseline="middle";for(let i=0;i<=4;i++){let y=top+(bottom-top)*i/4;ctx.strokeStyle="#214352";ctx.lineWidth=.7;ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(right,y);ctx.stroke();if(a?.length){ctx.fillStyle="#8da9b8";ctx.fillText(Math.round(max-(max-min)*i/4),4,y)}}for(let i=0;i<=5;i++){let x=left+(right-left)*i/5;ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,bottom);ctx.stroke();if(times?.length){ctx.fillStyle="#8da9b8";ctx.textAlign=i===5?"right":"center";ctx.fillText((times.at(-1)*i/5).toFixed(1)+(i===5?" ms":""),x,bottom+12)}}ctx.textAlign="center";if(!a?.length||!b?.length){ctx.fillStyle="#8da9b8";ctx.fillText(tr("No measured signal to display"),w/2,h/2);return}for(const [data,color] of [[a,"#37d9f2"],[b,"#3bd4ae"]]){ctx.strokeStyle=color;ctx.lineWidth=1.25;ctx.beginPath();data.forEach((v,i)=>{let x=left+(right-left)*i/(data.length-1),y=bottom-(bottom-top)*(v-min)/(max-min);if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y)});ctx.stroke()}}
let hitNodes=[];
const fieldSegments=[ [[-4,-2],[4,-2]], [[4,-2],[4,2]], [[4,2],[-4,2]], [[-4,2],[-4,-2]], [[-4,0],[4,0]], [[0,-2],[0,2]] ];
const fieldNodes=[[-4,-2],[0,-2],[4,-2],[-4,2],[0,2],[4,2]];
function drawTwin(){let el=$("twinCanvas");if(!el)return;let c=canvasContext(el);if(!c)return;let {ctx,w,h}=c;let isLab=lab(),angle=camera.view==="2D"?0:camera.yaw,pitch=camera.view==="2D"?Math.PI/2:camera.pitch;let scale=Math.min(w/12,h/7.3)*camera.zoom;let ox=w*.5,oy=h*.55;
function project(x,y,z=0){let rx=x*Math.cos(angle)-y*Math.sin(angle),ry=x*Math.sin(angle)+y*Math.cos(angle);return [ox+rx*scale,oy+ry*Math.sin(pitch)*scale-z*Math.cos(pitch)*scale]}
function poly(points,fill,stroke){ctx.beginPath();points.forEach((p,i)=>{let [x,y]=project(...p);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y)});ctx.closePath();if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke()}}
function line(p,q,color,width=1,glow=0){let a=project(...p),b=project(...q);ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.strokeStyle=color;ctx.lineWidth=width;ctx.lineCap="round";ctx.shadowColor=color;ctx.shadowBlur=glow;ctx.stroke();ctx.shadowBlur=0}
let X=4.9,Y=isLab?1.75:3.0;let corners=[[-X,-Y,0],[X,-Y,0],[X,Y,0],[-X,Y,0]];
// Draw slab faces in camera depth order.
let faces=corners.map((p,i)=>{let q=corners[(i+1)%4];return {p,q,d:(p[0]+q[0])*Math.sin(angle)+(p[1]+q[1])*Math.cos(angle)}}).sort((a,b)=>a.d-b.d);
for(const {p,q} of faces)poly([p,q,[q[0],q[1],-.55],[p[0],p[1],-.55]],"#0d303d","#235060");
poly(corners,"#0c2936","#285869");
for(let x=-4.5;x<=4.5;x+=.5)line([x,-Y,0.01],[x,Y,.01],"#14404b",.6);
for(let y=-Y;y<=Y;y+=.5)line([-X,y,.01],[X,y,.01],"#14404b",.6);
poly([[-X+.15,-Y+.15,.02],[X-.15,-Y+.15,.02],[X-.15,Y-.15,.02],[-X+.15,Y-.15,.02]],null,"#1a4b58");
let segs=isLab?[[[-4,0],[4,0]]]:fieldSegments;
const thick=Math.max(5,scale*.23);
segs.forEach(([p,q])=>{line([...p,.05],[...q,.05],"#06121a",thick*2.4);line([...p,.3],[...q,.3],"#123d4c",thick*1.8);line([...p,.36],[...q,.36],"#178da5",thick*1.25);line([...p,.43],[...q,.43],"#20c4df",thick*.67,4);line([...p,.48],[...q,.48],"#80edfa",Math.max(1,thick*.14))});
let nodes=isLab?[[-4,0],[4,0]]:fieldNodes;hitNodes=[];ctx.font="11px Segoe UI";ctx.textBaseline="middle";ctx.textAlign="center";
nodes.forEach((n,i)=>{let [x,y]=project(...n,.55),[tx,ty]=project(...n,.96),name=isLab?(i?"Sensor A":"Sensor B"):"N-0"+(i+1),id=isLab?(i?"A":"B"):name;line([...n,.1],[...n,.78],"#1c5770",Math.max(4,thick*.8));ctx.fillStyle="#0b2935";ctx.strokeStyle="#33a1ad";ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,thick*.75,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle="#3bd4ae";ctx.shadowBlur=8;ctx.shadowColor="#3bd4ae";ctx.beginPath();ctx.arc(tx,ty,4.4,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;if(selectedNode===id){ctx.strokeStyle="#f7be66";ctx.lineWidth=2;ctx.beginPath();ctx.arc(tx,ty,10,0,Math.PI*2);ctx.stroke()}ctx.fillStyle="#d7edf3";ctx.fillText(tr(name),tx,ty-14);hitNodes.push({x:tx,y:ty,id});});
let marker=null,caption="";
if(isLab){let p=pred();if(p?.zone&&p.position_fraction_for_display!=null){marker=[-4+8*p.position_fraction_for_display,0];caption=zone(p.zone)}}else if(simEvent){let [start,end]=fieldSegments[simEvent.segment-1];marker=[(start[0]+end[0])/2,(start[1]+end[1])/2];caption="P-0"+simEvent.segment+" · simulation"}
if(marker){let [x,y]=project(...marker,.58);ctx.strokeStyle="#ff6379";ctx.shadowBlur=12;ctx.shadowColor="#ff6379";ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,10,0,Math.PI*2);ctx.stroke();ctx.shadowBlur=0;ctx.fillStyle="#ff6379";ctx.beginPath();ctx.arc(x,y,4.5,0,Math.PI*2);ctx.fill();let t=tr(caption),boxW=Math.min(180,Math.max(105,ctx.measureText(t).width+20)),bx=Math.max(8,Math.min(w-boxW-8,x+25)),by=Math.max(38,y-52);ctx.strokeStyle="#ff6379";ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(bx,by+24);ctx.stroke();ctx.fillStyle="#34202c";ctx.fillRect(bx,by,boxW,31);ctx.strokeStyle="#a34a62";ctx.strokeRect(bx,by,boxW,31);ctx.fillStyle="#ffb1bc";ctx.fillText(t,bx+boxW/2,by+15)}
if(isLab){let a=project(-4,0,-.02),b=project(4,0,-.02);let lbl=project(0,1.25,.02);ctx.fillStyle="#8da9b8";ctx.fillText(tr("27 cm physical span · zone marker only"),lbl[0],lbl[1]+13)}
document.querySelectorAll("[data-view]").forEach(b=>b.classList.toggle("on",b.dataset.view===camera.view));
let n=$("stageNote");if(selectedNode){let s=event()?.sensors?.[selectedNode];n.textContent=isLab?"Sensor "+selectedNode+(s?" · RMS "+fmt(s.rms_dc_counts)+" ADC counts":" · no reading"):"Selected "+selectedNode+" · simulated node"}else n.textContent=camera.view==="3D"?"Drag to rotate · select a sensor":"Top view · select a sensor";
localize(n.parentElement);
}
function bindTwin(){let el=$("twinCanvas"),drag=null;el.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY};el.setPointerCapture(e.pointerId)};el.onpointermove=e=>{if(!drag||camera.view!=="3D")return;camera.yaw+=(e.clientX-drag.x)*.009;camera.pitch=Math.max(.22,Math.min(1.35,camera.pitch+(e.clientY-drag.y)*.006));drag.x=e.clientX;drag.y=e.clientY;drawTwin()};el.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)<6){let r=el.getBoundingClientRect(),node=hitNodes.find(n=>Math.hypot(n.x-(e.clientX-r.left),n.y-(e.clientY-r.top))<22);selectedNode=node?.id||null;drawTwin()}drag=null};el.onpointercancel=()=>drag=null;el.onwheel=e=>{e.preventDefault();camera.zoom=Math.max(.6,Math.min(2,camera.zoom*(e.deltaY<0?1.1:.9)));drawTwin()};$("zoomIn").onclick=()=>{camera.zoom=Math.min(2,camera.zoom*1.15);drawTwin()};$("zoomOut").onclick=()=>{camera.zoom=Math.max(.6,camera.zoom/1.15);drawTwin()};$("resetCamera").onclick=()=>{camera={yaw:-.65,pitch:.60,zoom:1,view:"3D"};selectedNode=null;drawTwin()};document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>{camera.view=b.dataset.view;drawTwin()});drawTwin()}
$("nav").innerHTML=pages.map(([id,label,ico])=>'<button data-page="'+id+'"><span>'+ico+'</span>'+label+'</button>').join("");
localize(document.body);
$("nav").onclick=e=>{let b=e.target.closest("[data-page]");if(b){page=b.dataset.page;render()}};
$("source").onchange=e=>changeMode(e.target.value);
window.addEventListener("resize",()=>{drawTwin();drawWave()});
(async()=>{try{let [r,rec,s]=await Promise.all([api("/api/model"),api("/api/recordings"),api("/api/state")]);report=r;recordings=rec.events;mode=s.mode;state=s;lastRevision=s.revision;refresh();connectWS();if(mode==="recorded_replay"&&!s.latest_event&&recordings.length)await replay(0)}catch(e){notice("Backend unavailable: "+e.message);refresh();connectWS()}})();
