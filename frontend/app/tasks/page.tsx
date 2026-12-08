"use client";
import { useEffect, useState } from "react";
import { ArrowUpRight, Compass, Filter, LoaderCircle } from "lucide-react";
import { api } from "@/lib/api";
import Link from "next/link";

const categories = [
  {value:"", label:"Все направления"}, {value:"survey", label:"Опросы"}, {value:"app_install", label:"Приложения"},
  {value:"game", label:"Игры"}, {value:"video", label:"Видео"}, {value:"website_visit", label:"Сайты"},
  {value:"registration", label:"Сервисы"}, {value:"microtask", label:"Микрозадания"},
];
type Task = { id:string; title:string; description?:string; category:string; reward_rub?:string; provider_name?:string; estimated_seconds?:number };
export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [category, setCategory] = useState("");
  const [state, setState] = useState<"loading"|"ready"|"error">("loading");
  useEffect(() => {
    let active = true;
    setState("loading");
    api.get("/tasks", { params: category ? { category } : {} }).then(r => { if (active) { setTasks(r.data); setState("ready"); } }).catch(() => { if (active) { setTasks([]); setState("error"); } });
    return () => { active = false; };
  }, [category]);
  return <div className="inner-page">
    <div className="inner-heading"><div><div className="section-kicker"><span>КАТАЛОГ</span> / PLAYEARN</div><h1>Найдите своё<br/><em>следующее задание.</em></h1><p>Предложения партнёров появятся здесь после подключения. Условия каждого задания можно будет изучить до начала.</p></div><div className="inner-heading-mark"><Compass size={45} strokeWidth={1.2}/></div></div>
    <div className="catalog-top"><div><span className="catalog-label"><Filter size={14}/> НАПРАВЛЕНИЯ</span><div className="category-filters">{categories.map(c=><button key={c.value} type="button" aria-pressed={category === c.value} onClick={()=>setCategory(c.value)} className={category === c.value ? "filter active" : "filter"}>{c.label}</button>)}</div></div><span className="catalog-count">{state === "ready" ? `${tasks.length} предложений` : "Каталог"}</span></div>
    {state === "loading" ? <div className="empty-state" role="status"><LoaderCircle className="loading-icon" size={28}/><h2>Загружаем каталог</h2></div> : state === "error" ? <div className="empty-state" role="status"><div className="empty-icon"><Compass size={26}/></div><h2>Не удалось загрузить каталог</h2><p>Сервис временно недоступен. В публичном режиме просмотра доступ к API может быть отключён.</p></div> : tasks.length === 0 ? <div className="empty-state"><div className="empty-icon"><Compass size={26}/></div><span className="empty-kicker">ПОКА ПУСТО</span><h2>Здесь появятся предложения</h2><p>Мы ещё работаем над подключением партнёров. Реальных заданий пока нет.</p></div> : <div className="task-grid">{tasks.map(t=><Link key={t.id} href={`/tasks/${t.id}`} className="task-card"><div className="task-card-meta">{t.provider_name || "Партнёр"}<ArrowUpRight size={17}/></div><h2>{t.title}</h2><p>{t.description}</p><div className="task-card-meta"><span>Условия у партнёра</span><strong>{t.reward_rub != null ? `${t.reward_rub} ₽` : "Уточняется"}</strong></div></Link>)}</div>}
    <div className="catalog-disclaimer"><span>i</span> Вознаграждение не гарантировано и может быть начислено только после подтверждения партнёром.</div>
  </div>;
}
