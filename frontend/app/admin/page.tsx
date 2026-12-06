"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
export default function AdminPage() {
  const [stats, setStats] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [wds, setWds] = useState<any[]>([]);
  const load = () => { api.get("/admin/stats").then(r=>setStats(r.data)).catch(()=>{}); api.get("/admin/users").then(r=>setUsers(r.data)).catch(()=>{}); api.get("/admin/withdrawals").then(r=>setWds(r.data)).catch(()=>{}); };
  useEffect(()=>{ load(); }, []);
  if (!stats) return <p>Требуется авторизация администратора (токен type=admin).</p>;
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Админ-панель</h1>
      <div className="grid md:grid-cols-4 gap-4">{[["Пользователи", stats.users],["Выполнения", stats.completions],["Выплачено ₽", stats.paid_rub],["Ожидают вывода", stats.pending_withdrawals]].map(([k,v])=>(<div key={k as string} className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><p className="text-sm text-slate-500">{k}</p><p className="text-xl font-bold">{v}</p></div>))}</div>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm"><h2 className="font-bold">Пользователи</h2>{users.map(u=>(<div key={u.id} className="py-2 border-b last:border-0 text-sm flex justify-between"><span>{u.email}</span><span>{u.is_blocked ? "blocked" : "active"}</span></div>))}</div>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm"><h2 className="font-bold">Выводы</h2>{wds.map(w=>(<div key={w.id} className="py-2 border-b last:border-0 text-sm flex justify-between"><span>{w.amount_rub} ₽ · {w.network}</span><span>{w.status}</span></div>))}</div>
    </div>
  );
}
