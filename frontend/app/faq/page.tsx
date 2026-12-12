import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
const questions = [
  ["Что такое PlayEarn?", "PlayEarn — разрабатываемая платформа, которая планирует объединять задания партнёров в одном интерфейсе."],
  ["Когда появятся задания?", "После подключения и проверки партнёрских интеграций. Пока реальные предложения недоступны."],
  ["Как будет происходить начисление?", "Только после подтверждения выполнения партнёром. Финансовый учёт пока не реализован, доход не гарантируется."],
  ["Можно ли вывести деньги?", "Нет. Вывод средств и платёжная интеграция пока не реализованы и отключены."],
  ["Работает ли подтверждение электронной почты?", "Нет, отправка писем пока не реализована. Не используйте реальные данные при тестировании."],
];
export default function FaqPage() {
  return <div className="inner-page faq-page"><div className="inner-heading"><div><div className="section-kicker"><span>ПОМОЩЬ</span> / PLAYEARN</div><h1>Хороший вопрос.<br/><em>Честный ответ.</em></h1><p>Собрали главное о платформе и её текущем состоянии.</p></div></div><div className="faq-list">{questions.map(([q,a],i)=><details key={q} className="faq-item"><summary><span className="faq-num">0{i+1}</span><span>{q}</span><span className="faq-plus">+</span></summary><p>{a}</p></details>)}</div><div className="faq-contact"><div><h2>Остались вопросы?</h2><p>Раздел поддержки доступен в тестовом режиме при включённом API.</p></div><Link href="/support">Перейти в поддержку <ArrowUpRight size={16}/></Link></div></div>;
}
