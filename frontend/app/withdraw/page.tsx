"use client";
import { useState } from "react";
import Link from "next/link";
import { ArrowUpRight, ShieldCheck } from "lucide-react";

export default function WithdrawPage() {
  const [phone, setPhone] = useState("");
  const [bank, setBank] = useState("");
  const [amount, setAmount] = useState("");
  return <div className="inner-page sbp-page">
    <div className="section-kicker"><span>БАЛАНС</span> / ВЫВОД СРЕДСТВ</div>
    <div className="sbp-heading"><div><h1>Вывод через <em>СБП.</em></h1><p>В будущем заявки можно будет отправить на ручную проверку администратору.</p></div><div className="sbp-badge"><ShieldCheck size={16}/> Функция в разработке</div></div>
    <div className="sbp-layout"><div className="sbp-form-card"><h2>Данные для перевода</h2><p>Это предварительный интерфейс. Данные не отправляются и не сохраняются.</p>
      <form className="auth-form" onSubmit={e=>e.preventDefault()}>
        <label>Номер телефона<input type="tel" value={phone} onChange={e=>setPhone(e.target.value)} placeholder="+7 900 000-00-00" autoComplete="off" disabled /></label>
        <label>Банк получателя<input value={bank} onChange={e=>setBank(e.target.value)} placeholder="Название банка" autoComplete="off" disabled /></label>
        <label>Сумма в рублях<input inputMode="decimal" value={amount} onChange={e=>setAmount(e.target.value)} placeholder="0,00 ₽" autoComplete="off" disabled /></label>
        <button type="button" disabled className="auth-submit">Заявки пока недоступны</button>
      </form>
      <div className="sbp-note">Не вводите реальные банковские или персональные данные. Выводы, начисления и приём заявок пока отключены.</div>
    </div><aside className="sbp-aside"><span>КАК ЭТО БУДЕТ РАБОТАТЬ</span><ol><li><strong>Заявка</strong><p>Укажите сумму и данные для СБП после запуска функции.</p></li><li><strong>Проверка</strong><p>Администратор проверит заявку и доступный баланс.</p></li><li><strong>Перевод</strong><p>Статус выполнения будет указан только после подтверждения банком.</p></li></ol><Link href="/faq">Вопросы и ответы <ArrowUpRight size={15}/></Link></aside></div>
  </div>;
}
