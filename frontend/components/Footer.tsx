import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import Logo from "./Logo";

export default function Footer() {
  return <footer className="site-footer">
    <div className="footer-main">
      <div className="footer-brand"><Logo/><p>Пространство для полезных действий<br/>и новых возможностей.</p></div>
      <div className="footer-column"><span>Платформа</span><Link href="/#how-it-works">Как это работает</Link><Link href="/tasks">Задания</Link><Link href="/faq">Вопросы и ответы</Link></div>
      <div className="footer-column"><span>Информация</span><Link href="/rules">Правила</Link><Link href="/privacy">Конфиденциальность</Link><Link href="/support">Поддержка <ArrowUpRight size={13}/></Link></div>
      <div className="footer-note"><span className="status-dot"/> Проект в разработке</div>
    </div>
    <div className="footer-bottom"><span>© {new Date().getFullYear()} PlayEarn</span><span>Создаём платформу ответственно.</span></div>
  </footer>;
}
