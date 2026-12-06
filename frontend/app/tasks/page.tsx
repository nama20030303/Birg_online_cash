"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import Link from "next/link";
const CATS = ["", "video", "survey", "app_install", "registration", "game", "website_visit", "microtask"];
export default function TasksPage() {
  const [tasks, setTasks] = useState<any[]>([]);
  const [cat, setCat] = useState("");
  const [msg, setMsg] = useState("");
  const load = () => api.get("/tasks", { params: cat ? { category: cat } : {} }).then(r=>setTasks(r.data)).catch(()=>setMsg("Нет доступных предложений. Партнёрские задания ещё не подключены."));
  useEffect(()=>{ load(); }, [cat]);
  const openWall = async () => {
    try { const r = await api.get("/tasks/offerwall-url"); window.open(r.data.url, "_blank"); }
    catch { setMsg("Offerwall не подключён: отсутствуют API-ключи."); }
  };
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-3 items-center justify-between">
        <h1 className="text-2xl font-bold text-navy dark:text-white">Каталог заданий</h1>
        <button disabled className="px-5 py-2 rounded-full bg-slate-400 text-white font-semibold cursor-not-allowed">Offerwall пока недоступен</button>
      </div>
      <div className="flex gap-2 flex-wrap">{CATS.map(c=>(<button key={c} onClick={()=>setCat(c)} className={`px-4 py-2 rounded-full text-sm border ${cat===c?"bg-brand text-white border-brand":"border-slate-300 dark:border-slate-700"}`}>{c||"Все"}</button>))}</div>
      {msg && <div className="bg-amber-50 dark:bg-amber-900/20 border border-amber-200 rounded-2xl p-4 text-sm">{msg}</div>}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {tasks.map(t=>(
          <Link key={t.id} href={`/tasks/${t.id}`} className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm hover:shadow-md transition">
            <p className="text-xs text-slate-500">{t.provider_name || "PlayEarn"} · {t.category}</p>
            <h3 className="font-bold mt-1">{t.title}</h3>
            <p className="text-sm text-slate-500 mt-1 line-clamp-2">{t.description}</p>
            <div className="mt-3 flex justify-between items-center"><span className="font-bold text-brand">{t.reward_rub ?? "—"} ₽</span><span className="text-xs text-slate-500">{t.estimated_seconds ? `${t.estimated_seconds} сек` : ""}</span></div>
          </Link>
        ))}
      </div>
      {tasks.length===0 && !msg && <p className="text-slate-500 text-sm">Заданий пока нет. Подключение и учёт заданий ещё не завершены.</p>}
    </div>
  );
}
