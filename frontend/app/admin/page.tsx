"use client";
import { useEffect, useState } from "react";

type Item = {id:string; user_id:string; phone:string; bank_name:string; amount_rub:string; status:string; bank_reference?:string};
const labels:Record<string,string> = {created:"Создана",review:"Проверяется",approved:"Одобрена",processing:"В обработке",uncertain:"Требует сверки",completed:"Тест завершён",rejected:"Отклонена"};
export default function AdminPage() {
  const [sandbox,setSandbox]=useState(false); const [email,setEmail]=useState(""); const [password,setPassword]=useState("");
  const [otp,setOtp]=useState(""); const [token,setToken]=useState(""); const [items,setItems]=useState<Item[]>([]); const [message,setMessage]=useState(""); const [busy,setBusy]=useState(false);
  useEffect(()=>{fetch('/api/v1/manual-sbp/status').then(r=>r.json()).then(data=>setSandbox(data.sandbox)).catch(()=>setMessage('API недоступен.'));},[]);
  async function request(path:string, init:RequestInit={}) {
    const r=await fetch('/api/v1/manual-sbp'+path,{...init,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})}});
    const data=await r.json().catch(()=>({})); if(!r.ok) throw new Error(typeof data.detail==='string'?data.detail:'Не удалось выполнить запрос'); return data;
  }
  async function login(e:React.FormEvent) { e.preventDefault(); setBusy(true); setMessage(''); try {const data=await request('/admin/login',{method:'POST',body:JSON.stringify({email,password,otp})}); setToken(data.access_token); setPassword('');setOtp('');}catch(e){setMessage(e instanceof Error?e.message:'Ошибка входа');}finally{setBusy(false);} }
  async function logout(){try{await request('/admin/logout',{method:'POST'});setMessage('Сессия завершена.');}catch{setMessage('Не удалось подтвердить отзыв сессии на сервере. Она истечёт автоматически.');}finally{setToken('');setItems([]);}}
  async function load(){try{setItems(await request('/admin/requests'));setMessage('');}catch(e){setMessage(e instanceof Error?e.message:'Ошибка загрузки');}}
  useEffect(()=>{if(token) load();},[token]);
  async function action(item:Item, command:string){
    let note='',reference='';
    if(command==='uncertain'){note=window.prompt('Почему результат теста неизвестен?')?.trim() || ''; if(!note)return;}
    if(command==='reject'){note=window.prompt('Причина отказа в тестовой заявке:')?.trim() || ''; if(!note)return;}
    if(command==='complete'){reference=window.prompt('Введите вымышленный номер операции для теста. Реальный перевод не выполняется:')?.trim() || ''; if(!reference)return;}
    if(!window.confirm('Подтвердить тестовое изменение статуса? Реальный платёж не выполняется.')) return;
    setBusy(true); try{await request(`/admin/requests/${item.id}/action`,{method:'POST',body:JSON.stringify({action:command,note,bank_reference:reference})}); await load();}catch(e){setMessage(e instanceof Error?e.message:'Ошибка');}finally{setBusy(false);}
  }
  if(!sandbox) return <div className="inner-page"><h1 className="text-2xl font-bold">Панель администратора</h1><p className="mt-4">Ручные выплаты отключены. Тестовая панель доступна только в изолированной локальной среде.</p></div>;
  return <div className="inner-page"><div className="section-kicker"><span>PLAYEARN</span> / ТЕСТОВАЯ АДМИН-ПАНЕЛЬ</div><h1 className="text-3xl font-bold mt-6">Заявки на ручную проверку</h1><p className="mt-3 text-sm">Изолированный тест. Никакие банковские переводы не выполняются; используйте только вымышленные данные.</p>
    {message && <p role="alert" className="mt-4 text-sm text-red-500">{message}</p>}
    {!token ? <form onSubmit={login} className="auth-form max-w-md"><label>Email тестового администратора<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required autoComplete="username"/></label><label>Пароль<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required autoComplete="current-password"/></label><label>Код из приложения-аутентификатора<input inputMode="numeric" pattern="[0-9]{6}" maxLength={6} value={otp} onChange={e=>setOtp(e.target.value)} required autoComplete="one-time-code" /></label><button disabled={busy} className="auth-submit">Войти в тестовую панель</button></form> : <><div className="mt-6 flex gap-4"><button type="button" onClick={load} className="underline">Обновить</button><button type="button" onClick={logout} className="underline">Выйти</button></div><div className="mt-6 space-y-4">{items.length===0 && <p>Тестовых заявок нет.</p>}{items.map(item=><div key={item.id} className="sbp-form-card"><div className="font-bold">{item.amount_rub} условных ₽ · {labels[item.status] || item.status}</div><div className="text-sm mt-2">{item.phone} · {item.bank_name}</div><div className="text-xs mt-2">Заявка: {item.id}</div>{item.bank_reference && <div className="text-xs mt-2">Тестовый номер: {item.bank_reference}</div>}<div className="mt-4 flex flex-wrap gap-3">{item.status==='created' && <button disabled={busy} className="underline" onClick={()=>action(item,'review')}>На проверку</button>}{item.status==='review' && <button disabled={busy} className="underline" onClick={()=>action(item,'approve')}>Одобрить</button>}{item.status==='approved' && <button disabled={busy} className="underline" onClick={()=>action(item,'claim')}>Взять в обработку</button>}{['processing','uncertain'].includes(item.status) && <button disabled={busy} className="underline" onClick={()=>action(item,'complete')}>Завершить тест</button>}{item.status==='processing' && <button disabled={busy} className="underline" onClick={()=>action(item,'uncertain')}>Нужна сверка</button>}{['created','review','approved'].includes(item.status) && <button disabled={busy} className="underline" onClick={()=>action(item,'reject')}>Отклонить</button>}</div></div>)}</div></>}
  </div>;
}
