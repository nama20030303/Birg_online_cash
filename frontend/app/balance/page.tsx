"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
export default function BalancePage() {
  const [w, setW] = useState<any>(null);
  const [txs, setTxs] = useState<any[]>([]);
  useEffect(()=>{ api.get("/finance/wallet").then(r=>setW(r.data)); api.get("/finance/transactions").then(r=>setTxs(r.data)); }, []);
  if (!w) return <p>Загрузка…</p>;
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Баланс</h1>
      <div className="grid md:grid-cols-4 gap-4">
        {[["Доступно", w.available_rub+" ₽"],["Заморожено", w.frozen_rub+" ₽"],["Ожидает", w.pending_rub+" ₽"],["Всего", w.total_earned_rub+" ₽"]].map(([k,v])=>(<div key={k} className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">{k}</p><p className="text-xl font-bold">{v}</p></div>))}
      </div>
      <p className="text-sm text-slate-500">{w.available_usdt_equiv != null ? `Эквивалент: ${w.available_usdt_equiv} USDT (курс ${w.usdt_rub_rate} ₽/USDT)` : "Курс USDT не настроен"}</p>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
        <h2 className="font-bold">История транзакций</h2>
        {txs.map(t=>(<div key={t.id} className="py-2 border-b last:border-0 text-sm flex justify-between"><span>{t.type} · {t.description}</span><span>{t.amount_rub} ₽</span></div>))}
      </div>
    </div>
  );
}
