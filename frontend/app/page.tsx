import Link from "next/link";
export default function Home() {
  return (
    <div className="space-y-8">
      <section className="bg-white dark:bg-slate-900 rounded-2xl shadow-sm p-8 md:p-12">
        <h1 className="text-3xl md:text-5xl font-extrabold text-navy dark:text-white">Зарабатывайте на заданиях с <span className="text-brand">PlayEarn</span></h1>
        <p className="mt-4 text-slate-600 dark:text-slate-300 max-w-2xl">Разрабатываем сервис заданий и вознаграждений. Партнёрские интеграции и выплаты ещё недоступны.</p>
        <div className="mt-6 flex gap-3 flex-wrap">
          <Link href="/register" className="px-6 py-3 rounded-full bg-brand text-white font-semibold">Начать зарабатывать</Link>
          <Link href="/tasks" className="px-6 py-3 rounded-full border border-slate-300 dark:border-slate-700 font-semibold">К заданиям</Link>
        </div>
      </section>
      <section className="grid md:grid-cols-3 gap-4">
        {[{t:"Просмотр видео",d:"Смотрите видео и получайте награды"},{t:"Опросы",d:"Отвечайте на вопросы"},{t:"Игры и приложения",d:"Тестируйте и достигайте уровней"}].map(c=>(
          <div key={c.t} className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
            <h3 className="font-bold text-navy dark:text-white">{c.t}</h3><p className="text-sm text-slate-500 mt-1">{c.d}</p>
          </div>
        ))}
      </section>
      <section className="bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm">
        <h2 className="font-bold text-navy dark:text-white">Новости платформы</h2>
        <p className="text-sm text-slate-500 mt-2">Интеграции и финансовый учёт находятся в разработке.</p>
      </section>
    </div>
  );
}
