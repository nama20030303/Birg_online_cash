export default function FaqPage() {
  return <div className="max-w-2xl mx-auto space-y-4"><h1 className="text-2xl font-bold text-navy dark:text-white">FAQ</h1>{[["Как вывести деньги?","Раздел «Вывод»: сеть TRC20/TON, адрес, сумма от 100 ₽."],["Когда начисление?","После подтверждения партнёра через postback."],["Что если нет заданий?","Партнёрские задания ещё не подключены — дождитесь синхронизации."]].map(([q,a])=>(<div key={q} className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm"><b>{q}</b><p className="text-sm text-slate-500 mt-1">{a}</p></div>))}</div>;
}
