"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
export default function WithdrawPage() {
  const [network, setNetwork] = useState("TRC20");
  const [address, setAddress] = useState("");
  const [amount, setAmount] = useState("");
  const [msg, setMsg] = useState("");
  const [list, setList] = useState<any[]>([]);
  const load = () => api.get("/finance/withdrawals").then(r=>setList(r.data)).catch(()=>{});
  useEffect(()=>{ load(); }, []);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    try { await api.post("/finance/withdrawals", { network, wallet_address: address, amount_rub: amount }); setMsg("Заявка создана. Статус: создана."); load(); }
    catch (err:any) { setMsg(err?.response?.data?.detail || "Ошибка"); }
  };
  return (
    <div className="max-w-xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Вывод в USDT</h1>
      <form onSubmit={submit} className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm space-y-4">
        <select className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" value={network} onChange={e=>setNetwork(e.target.value)}><option>TRC20</option><option>TON</option></select>
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Адрес кошелька" value={address} onChange={e=>setAddress(e.target.value)} required />
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Сумма (₽, мин. 100)" value={amount} onChange={e=>setAmount(e.target.value)} required />
        <button disabled className="w-full py-3 rounded-full bg-slate-400 text-white font-semibold cursor-not-allowed">Вывод пока недоступен</button>
        {msg && <p className="text-sm">{msg}</p>}
        <p className="text-xs text-slate-500">Платёжная интеграция и ручная обработка не реализованы. Заявки не принимаются.</p>
      </form>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
        <h2 className="font-bold">История выводов</h2>
        {list.map(w=>(<div key={w.id} className="py-2 border-b last:border-0 text-sm flex justify-between"><span>{w.network} · {w.wallet_address.slice(0,12)}…</span><span>{w.amount_rub} ₽ · {w.status}</span></div>))}
      </div>
    </div>
  );
}
