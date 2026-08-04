const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? '').replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
let busy = false;

function notice(message, ok=true){const n=$('#notice');n.hidden=false;n.className='notice '+(ok?'ok':'err');n.textContent=message;setTimeout(()=>n.hidden=true,3000)}
async function api(url, options={}){const r=await fetch(url,{headers:{'Content-Type':'application/json'},...options});const data=await r.json();if(!r.ok) throw new Error(data.thong_bao||'Có lỗi xảy ra');return data}

function render(data){
  const c=data.cau_hinh,t=data.tai_nguyen;
  $('#badges').innerHTML=`<span>${c.so_phong_toi_da} phòng khám</span><span>${c.so_may_toi_da} máy chẩn đoán</span><span>${c.so_y_ta_toi_da} y tá</span>`;
  $('#room-free').textContent=`${t.phong_trong} phòng trống`;
  $('#clock').textContent=data.dong_ho;
  $('#queue-count').textContent=`Hàng chờ: ${data.hang_doi.length}/${c.so_benh_nhan_cho_toi_da}`;
  $('#resources').innerHTML=[['Semaphore phòng trống',t.phong_trong,c.so_phong_toi_da],['Máy chẩn đoán',t.may_con_lai,c.so_may_toi_da],['Y tá hỗ trợ',t.y_ta_con_lai,c.so_y_ta_toi_da]].map(x=>`<div class="resource"><small>${x[0]}</small><strong>${x[1]}/${x[2]}</strong><progress max="${x[2]}" value="${x[1]}"></progress></div>`).join('');
  $('#rooms').innerHTML=data.phong.map(p=>{const b=p.benh_nhan;return `<article class="room ${b?'busy':''}"><span class="status">${b?'Đang bận':'Đang trống'}</span><h3>Phòng Bác sĩ ${p.so_phong}</h3><p>${b?`${esc(b.ma)} · ${esc(b.ho_ten)}<br>${esc(b.muc_do)} · Máy: ${b.tai_nguyen_can[0]} · Y tá: ${b.tai_nguyen_can[1]}`:'Sẵn sàng tiếp nhận tiến trình mới.'}</p></article>`}).join('');
  $('#queue-body').innerHTML=data.hang_doi.length?data.hang_doi.map(b=>`<tr><td>${esc(b.ma)}</td><td>${esc(b.ho_ten)}</td><td>${esc(b.muc_do)}</td><td>Máy:${b.tai_nguyen_can[0]} · Y tá:${b.tai_nguyen_can[1]}</td></tr>`).join(''):'<tr><td colspan="4">Không có bệnh nhân chờ</td></tr>';
  $('#active-body').innerHTML=data.dang_kham.length?data.dang_kham.map(b=>`<tr><td>${esc(b.ma)}</td><td>${esc(b.ho_ten)}</td><td>${esc(b.muc_do)}</td><td>Phòng ${b.so_phong} · Máy:${b.tai_nguyen_can[0]} · Y tá:${b.tai_nguyen_can[1]}</td></tr>`).join(''):'<tr><td colspan="4">Không có tiến trình đang xử lý</td></tr>';
  const log=$('#log');log.innerHTML=data.nhat_ky.map(x=>`<div class="log-line"><span class="time">[${esc(x.thoi_gian)}]</span> <span class="${esc(x.loai)}">[${esc(x.loai)}]</span> ${esc(x.noi_dung)}</div>`).join('');log.scrollTop=log.scrollHeight;
}
async function refresh(){if(busy)return;try{render(await api('/api/trang-thai'))}catch(e){console.error(e)}}

$('#patient-form').addEventListener('submit',async e=>{e.preventDefault();busy=true;try{const fd=new FormData(e.currentTarget);const d=await api('/api/tiep-nhan',{method:'POST',body:JSON.stringify({ho_ten:fd.get('ho_ten'),muc_do:fd.get('muc_do')})});notice(d.thong_bao);$('#ho-ten').value=''}catch(e){notice(e.message,false)}finally{busy=false;refresh()}});
$('#random-btn').onclick=async()=>{busy=true;try{const d=await api('/api/ngau-nhien',{method:'POST',body:'{}'});notice(d.thong_bao)}catch(e){notice(e.message,false)}finally{busy=false;refresh()}};
$('#reset-btn').onclick=async()=>{if(!confirm('Bạn có chắc muốn xóa phiên mô phỏng hiện tại?\nDữ liệu SQLite vẫn được giữ lại.'))return;busy=true;try{const d=await api('/api/dat-lai',{method:'POST',body:'{}'});notice(d.thong_bao)}catch(e){notice(e.message,false)}finally{busy=false;refresh()}};
$('#history-btn').onclick=async()=>{try{const rows=await api('/api/lich-su');$('#history-body').innerHTML=rows.map(b=>`<tr><td>${esc(b.ma)}</td><td>${esc(b.ho_ten)}</td><td>${esc(b.muc_do)}</td><td>${esc(b.trang_thai)}</td><td>${esc(b.so_phong)}</td><td>${esc(b.thoi_gian_tiep_nhan)}</td><td>${esc(b.thoi_gian_bat_dau)}</td><td>${esc(b.thoi_gian_hoan_thanh)}</td></tr>`).join('');$('#history-dialog').showModal()}catch(e){notice(e.message,false)}};
$('#close-history').onclick=()=>$('#history-dialog').close();
refresh();setInterval(refresh,500);
