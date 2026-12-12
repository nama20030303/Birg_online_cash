"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";
export default function TaskDetail() {
  const params = useParams<{ id: string }>();
  const [task, setTask] = useState<any>(null);
  const [status, setStatus] = useState("");
  useEffect(()=>{ api.get(`/tasks/${params.id}`).then(r=>setTask(r.data)).catch(()=>{}); }, [params.id]);
  const start = async () => {
    try { const r = await api.post(`/tasks/${params.id}/start`); setStatus(`Статус: ${r.data.status}`); if (task?.url) window.open(task.url, "_blank"); }
    catch { setStatus("Ошибка начала задания"); }
  };
  if (!task) return <p>Загрузка…</p>;
  return (
    <div className="max-w-2xl mx-auto bg-white dark:bg-slate-900 rounded-2xl p-8 shadow-sm space-y-4">
      <h1 className="text-2xl font-bold">{task.title}</h1>
      <p className="text-slate-600 dark:text-slate-300">{task.description}</p>
      <p><b>Вознаграждение:</b> {task.reward_rub ?? task.reward_usdt} ₽</p>
      <p><b>Категория:</b> {task.category} · <b>Источник:</b> {task.provider_name}</p>
      <p><b>Инструкция:</b> Нажмите «Начать», выполните задание у партнёра. Начисление произойдёт после подтверждения партнёра.</p>
      <button disabled className="px-6 py-3 rounded-full bg-slate-400 text-white font-semibold cursor-not-allowed">Выполнение пока недоступно</button>
      {status && <p className="text-sm">{status}</p>}
      <div className="text-xs text-slate-500">Статусы: Доступно → Начато → Ожидает проверки → Подтверждено → Начислено / Отклонено</div>
    </div>
  );
}
