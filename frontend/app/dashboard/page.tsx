"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import Link from "next/link";
export default function DashboardPage() {
  const [me, setMe] = useState<any>(null);
  const [wallet, setWallet] = useState<any>(null);
  const [completions, setCompletions] = useState<any[]>([]);
  useEffect(() => {
    api.get("/users/me").then(r=>setMe(r.data)).catch(()=>{});
    api.get("/finance/wallet").then(r=>setWallet(r.data)).catch(()=>{});
    api.get("/tasks/my/completions").then(r=>setCompletions(r.data)).catch(()=>{});
  }, []);
  if (!me) return <p>Загрузка…</p>;
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Привет, {me.display_name || me.email}!</h1>
      <div className="bg-gradient-to-r from-brand to-emerald-600 text-white rounded-2xl p-8 shadow">
        <p className="text-sm opacity-80">Доступный баланс</p>
        <p className="text-4xl font-extrabold mt-1">{wallet?.available_rub ?? "0"} ₽</p>
        <p className="text-sm opacity-80 mt-1">{wallet?.available_usdt_equiv != null ? `≈ ${wallet.available_usdt_equiv} USDT` : "Курс USDT не настроен"} · Общий заработок: {wallet?.total_earned_rub ?? "0"} ₽</p>
        <div className="mt-4 flex gap-3"><Link href="/tasks" className="px-5 py-2 bg-white text-brand rounded-full font-semibold">К заданиям</Link><Link href="/withdraw" className="px-5 py-2 border border-white rounded-full font-semibold">Вывести</Link></div>
      </div>
      <div className="grid md:grid-cols-3 gap-4">
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">Заморожено</p><p className="text-xl font-bold">{wallet?.frozen_rub ?? 0} ₽</p></div>
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">Выполнено заданий</p><p className="text-xl font-bold">{completions.length}</p></div>
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">Реферальный код</p><p className="text-xl font-bold">{me.referral_code}</p></div>
      </div>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
        <h2 className="font-bold">Последние задания</h2>
        {completions.length===0 ? <p className="text-sm text-slate-500 mt-2">Пока нет выполненных заданий.</p> : completions.slice(0,5).map(c=>(<div key={c.id} className="py-2 border-b last:border-0 text-sm flex justify-between"><span>{c.status}</span><span>{c.user_reward_rub ?? c.reward_rub ?? ""} ₽</span></div>))}
      </div>
    </div>
  );
}
