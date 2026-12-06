"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
export default function SupportPage() {
  const [tickets, setTickets] = useState<any[]>([]);
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const load = () => api.get("/support/tickets").then(r=>setTickets(r.data)).catch(()=>{});
  useEffect(()=>{ load(); }, []);
  const create = async (e: React.FormEvent) => { e.preventDefault(); await api.post("/support/tickets", { subject, category: "general", message }); setSubject(""); setMessage(""); load(); };
  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Поддержка</h1>
      <form onSubmit={create} className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm space-y-4">
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Тема" value={subject} onChange={e=>setSubject(e.target.value)} required />
        <textarea className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Сообщение" value={message} onChange={e=>setMessage(e.target.value)} required />
        <button className="px-5 py-2 rounded-full bg-brand text-white">Отправить</button>
      </form>
      {tickets.map(t=>(
        <div key={t.id} className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
          <p className="font-bold">{t.subject} · {t.status}</p>
          {t.messages.map((m:any)=>(<p key={m.id} className="text-sm mt-2">{m.is_admin ? "🛠 " : "👤 "}{m.body}</p>))}
        </div>
      ))}
    </div>
  );
}
