"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
export default function ReferralsPage() {
  const [data, setData] = useState<any>(null);
  useEffect(()=>{ api.get("/referrals/me").then(r=>setData(r.data)).catch(()=>{}); }, []);
  if (!data) return <p>Загрузка…</p>;
  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Реферальная программа</h1>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
        <p className="text-sm text-slate-500">Ваша ссылка</p>
        <p className="font-mono break-all">{data.referral_link}</p>
        <button className="mt-3 px-4 py-2 rounded-full bg-brand text-white text-sm" onClick={()=>navigator.clipboard.writeText(data.referral_link)}>Копировать</button>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">Приглашено</p><p className="text-xl font-bold">{data.invited}</p></div>
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">Активных</p><p className="text-xl font-bold">{data.active}</p></div>
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">Заработано</p><p className="text-xl font-bold">{data.total_earned_rub} ₽</p></div>
      </div>
    </div>
  );
}
