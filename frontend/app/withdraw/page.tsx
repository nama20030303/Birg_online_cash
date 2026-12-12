"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowUpRight, ShieldCheck } from "lucide-react";
import { api } from "@/lib/api";

type Item = {id:string; amount_rub:string; bank_name:string; status:string; created_at:string};
const labels:Record<string,string> = {created:"Создана",review:"Проверяется",approved:"Одобрена",processing:"В обработке",uncertain:"Требует сверки",completed:"Тест завершён",rejected:"Отклонена"};
export default function WithdrawPage() {
  const [phone, setPhone] = useState(""); const [bank, setBank] = useState(""); const [amount, setAmount] = useState("");
  const [sandbox, setSandbox] = useState(false); const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState(""); const [items, setItems] = useState<Item[]>([]);
  const load = () => api.get("/manual-sbp/requests").then(r=>setItems(r.data)).catch(()=>setMessage("Войдите в тестовый аккаунт для просмотра заявок."));
  useEffect(()=>{ api.get("/manual-sbp/status").then(r=>{setSandbox(r.data.sandbox); if(r.data.sandbox) load();}).catch(()=>setMessage("Не удалось проверить доступность сервиса.")); }, []);
  async function submit(e:React.FormEvent) {
    e.preventDefault(); if (busy || !sandbox) return;
    setBusy(true); setMessage("");
    let key = sessionStorage.getItem("sbp_sandbox_request_key");
    if (!key) { key = crypto.randomUUID(); sessionStorage.setItem("sbp_sandbox_request_key", key); }
    try {
      await api.post("/manual-sbp/requests", {request_key:key,phone,bank_name:bank,amount_rub:amount.replace(",",".")});
      sessionStorage.removeItem("sbp_sandbox_request_key"); setMessage("Тестовая заявка создана. Никакой перевод не выполнен."); setAmount(""); load();
    } catch (err:any) { setMessage(typeof err?.response?.data?.detail === "string" ? err.response.data.detail : "Заявка не подтверждена. Повторите с теми же данными."); }
    finally { setBusy(false); }
  }
  return <div className="inner-page sbp-page">
    <div className="section-kicker"><span>БАЛАНС</span> / ВЫВОД СРЕДСТВ</div>
    <div className="sbp-heading"><div><h1>Вывод через <em>СБП.</em></h1><p>{sandbox ? "Изолированный тест заявок — реальные деньги и банковские переводы не используются." : "Заявки и ручная проверка находятся в разработке."}</p></div><div className="sbp-badge"><ShieldCheck size={16}/> {sandbox ? "Тестовая среда" : "Функция в разработке"}</div></div>
    <div className="sbp-layout"><div className="sbp-form-card"><h2>Данные для заявки</h2><p>{sandbox ? "Используйте только вымышленные данные. Баланс — условный." : "Заявки пока не принимаются."}</p>
      <form className="auth-form" onSubmit={submit}>
        <label>Тестовый номер телефона<input type="tel" value={phone} onChange={e=>setPhone(e.target.value)} placeholder="+79990000000" autoComplete="off" disabled={!sandbox || busy} required pattern="\+7[0-9]{10}" /></label>
        <label>Тестовый банк<input value={bank} onChange={e=>setBank(e.target.value)} placeholder="Название банка" autoComplete="off" disabled={!sandbox || busy} minLength={2} maxLength={120} required /></label>
        <label>Сумма в условных рублях<input inputMode="decimal" value={amount} onChange={e=>setAmount(e.target.value)} placeholder="100,00" autoComplete="off" disabled={!sandbox || busy} required /></label>
        <button type="submit" disabled={!sandbox || busy} className="auth-submit">{!sandbox ? "Заявки пока недоступны" : busy ? "Отправляем…" : "Создать тестовую заявку"}</button>
      </form>
      {message && <div role="status" className="sbp-note">{message}</div>}
      <div className="sbp-note">Не вводите реальные номера телефонов или реквизиты. Эта версия не подключена к банку и не переводит деньги.</div>
      {sandbox && <div className="sbp-note"><strong>История тестовых заявок</strong>{items.length === 0 ? <p>Пока нет заявок.</p> : items.map(i=><p key={i.id}>{i.amount_rub} ₽ · {i.bank_name} · {labels[i.status] || i.status}</p>)}</div>}
    </div><aside className="sbp-aside"><span>КАК ЭТО БУДЕТ РАБОТАТЬ</span><ol><li><strong>Заявка</strong><p>Сумма резервируется на балансе.</p></li><li><strong>Проверка</strong><p>Администратор рассматривает заявку.</p></li><li><strong>Перевод</strong><p>Тестовый статус не означает, что деньги были отправлены.</p></li></ol><Link href="/faq">Вопросы и ответы <ArrowUpRight size={15}/></Link></aside></div>
  </div>;
}
