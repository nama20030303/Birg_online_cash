"use client";
import { useEffect, useState } from "react";
import { api, clearTokens } from "@/lib/api";
import { useRouter } from "next/navigation";
export default function ProfilePage() {
  const router = useRouter();
  const [me, setMe] = useState<any>(null);
  const [name, setName] = useState("");
  const [notifs, setNotifs] = useState<any[]>([]);
  useEffect(()=>{ api.get("/users/me").then(r=>{setMe(r.data); setName(r.data.display_name||"");}); api.get("/notifications").then(r=>setNotifs(r.data)); }, []);
  const save = async () => { await api.patch("/users/me/profile", { display_name: name }); alert("Сохранено"); };
  const logoutAll = async () => { await api.post("/auth/logout-all"); clearTokens(); router.push("/login"); };
  if (!me) return <p>Загрузка…</p>;
  return (
    <div className="max-w-xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Профиль</h1>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm space-y-4">
        <p>Email: {me.email} {me.email_verified ? "✓" : "(не подтверждён)"}</p>
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" value={name} onChange={e=>setName(e.target.value)} placeholder="Имя" />
        <button onClick={save} className="px-5 py-2 rounded-full bg-brand text-white">Сохранить</button>
        <button onClick={logoutAll} className="ml-3 px-5 py-2 rounded-full border">Выйти из всех устройств</button>
      </div>
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
        <h2 className="font-bold">Уведомления</h2>
        {notifs.map(n=>(<div key={n.id} className="py-2 border-b last:border-0 text-sm"><b>{n.title}</b> — {n.body}</div>))}
      </div>
    </div>
  );
}
