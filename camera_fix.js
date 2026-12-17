/* =============================================================================
   SỬA LỖI "ĐANG VẼ THÌ TỰ ĐÓNG CAMERA"
   Chỉ thay 3 chỗ trong phần // ==== CAMERA ==== . Phần HTML giữ nguyên.

   NGUYÊN NHÂN
   1) Cử chỉ "3 ngón = đóng camera" (và "2 ngón = xóa") được kích hoạt chỉ bởi MỘT
      khung hình. Khi đang vẽ, các ngón còn lại co lỏng nên landmark của MediaPipe
      rung nhẹ, chỉ cần 1 khung hình bị đếm nhầm thành 3 ngón là camera đóng ngay.
      (lastAction ban đầu = 0 nên thời gian chờ 1200 ms cũng không bảo vệ được lần đầu.)
   2) Cách đếm ngón so sánh tọa độ y (đầu ngón cao hơn khớp giữa) nên sai khi tay
      nghiêng/xoay, và rất nhạy với nhiễu khi ngón co lỏng.

   CÁCH SỬA
   - Ngón duỗi/co được xác định bằng KHOẢNG CÁCH tới cổ tay (không phụ thuộc hướng tay).
   - Ngưỡng có vùng đệm: > 1.15 là duỗi, < 1.0 là co, ở giữa là "chưa rõ" (không kích hoạt gì).
   - Cử chỉ phải được GIỮ liên tục: nắm đấm 0.25 s, 2 ngón 0.7 s, 3 ngón 1.5 s.
   ============================================================================= */


// ---------- (1) DÁN NGAY SAU dòng:  let processId=null, fistFrames=0; ----------
const MIRROR_CAMERA=false;                      // false: hình gốc của camera | true: lật gương
const HOLD_MS={fist:250,two:700,three:1500};    // phải GIỮ cử chỉ đủ lâu (ms) mới kích hoạt
let gestureName=null,gestureSince=0;


// ---------- (2) Trong sự kiện click của cameraBtn, THAY dòng: ----------
//     cameraVideo.style.transform="scaleX(-1)";
// BẰNG:
//     cameraVideo.style.transform=MIRROR_CAMERA?"scaleX(-1)":"none";


// ---------- (3) XÓA 3 hàm cũ onHandResults, countFingers, isFist rồi DÁN khối này ----------

// ==================== NHẬN DIỆN CỬ CHỈ ====================
// Khoảng cách 2 điểm (nhân x với tỉ lệ khung hình để không bị méo)
function handDist(a,b){
    const ar=(cameraVideo.videoWidth/cameraVideo.videoHeight)||4/3;
    return Math.hypot((a.x-b.x)*ar,a.y-b.y);
}

// Đầu ngón xa cổ tay gấp bao nhiêu lần khớp giữa: > 1.15 là duỗi, < 1.0 là co
function fingerRatio(hand,tip,pip){
    return handDist(hand[tip],hand[0])/handDist(hand[pip],hand[0]);
}

// Phân loại cử chỉ: "draw" | "fist" | "two" | "three" | "other"
function classifyGesture(hand){
    const r=[fingerRatio(hand,8,6),fingerRatio(hand,12,10),   // trỏ, giữa
             fingerRatio(hand,16,14),fingerRatio(hand,20,18)];  // áp út, út
    const ext=r.map(v=>v>1.15);
    const n=ext.filter(Boolean).length;

    if(r.every(v=>v<1.0))return "fist";                       // cả 4 ngón co rõ ràng
    if(ext[0]&&n===1)return "draw";                           // chỉ ngón trỏ duỗi
    if(ext[0]&&ext[1]&&n===2)return "two";                    // trỏ + giữa
    if(ext[0]&&ext[1]&&ext[2]&&n===3)return "three";          // trỏ + giữa + áp út
    return "other";
}

// Thời gian (ms) mà cử chỉ hiện tại đã được giữ liên tục
function gestureHeld(name){
    const now=Date.now();
    if(name!==gestureName){gestureName=name;gestureSince=now;}
    return now-gestureSince;
}

// ==================== XỬ LÝ BÀN TAY ====================
function onHandResults(results){
    if(!cameraRunning)return;

    // Mất dấu tay: dừng vẽ và bỏ đếm thời gian giữ cử chỉ
    if(!results.multiHandLandmarks||results.multiHandLandmarks.length===0){
        drawing=false;
        lastPoint=null;
        gestureName=null;
        return;
    }

    const hand=results.multiHandLandmarks[0];
    const gesture=classifyGesture(hand);
    const held=gestureHeld(gesture);
    if(gesture!=="fist")wasFist=false;

    // NẮM ĐẤM: giữ đủ 0.25 giây mới kết thúc nét vẽ và nhận dạng
    if(gesture==="fist"){
        if(wasFist)return;                       // đã nhận dạng rồi, chờ mở tay ra
        cameraStatus.textContent="✊ Đang kết thúc nét vẽ...";
        if(held>=HOLD_MS.fist){
            drawing=false;
            lastPoint=null;
            wasFist=true;
            if(points.length>=20){
                recognizeDrawing();
            }else{
                cameraStatus.textContent="Nét vẽ quá ngắn, hãy vẽ lại";
            }
        }
        return;
    }

    // HAI NGÓN: giữ đủ 0.7 giây mới xóa nét vẽ
    if(gesture==="two"){
        cameraStatus.textContent="✌️ Giữ 2 ngón để xóa nét vẽ...";
        if(held>=HOLD_MS.two&&Date.now()-lastAction>800){
            drawing=false;
            lastPoint=null;
            clearDrawing();
            lastAction=Date.now();
        }
        return;
    }

    // BA NGÓN: giữ đủ 1.5 giây mới đóng camera
    if(gesture==="three"){
        const left=Math.max(0,Math.ceil((HOLD_MS.three-held)/1000));
        cameraStatus.textContent="🤟 Giữ 3 ngón để đóng camera ("+left+"s)...";
        if(held>=HOLD_MS.three){
            lastAction=Date.now();
            gestureName=null;
            closeCamera();
        }
        return;
    }

    // MỘT NGÓN TRỎ: vẽ
    if(gesture==="draw"){
        drawing=true;
        cameraStatus.textContent="☝️ Đang vẽ";
        // Video có lật gương thì trục x của bàn tay cũng phải đảo theo
        const nx=MIRROR_CAMERA?1-hand[8].x:hand[8].x;
        drawPoint(nx*drawCanvas.width,hand[8].y*drawCanvas.height);
        return;
    }

    // Các tư thế còn lại: dừng vẽ
    drawing=false;
    lastPoint=null;
    cameraStatus.textContent="Duỗi ngón trỏ để vẽ, nắm đấm để nhận dạng";
}
