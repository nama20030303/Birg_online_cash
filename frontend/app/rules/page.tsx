import Link from "next/link";
export default function RulesPage() {
  return <div className="legal-page"><div className="section-kicker"><span>ИНФОРМАЦИЯ</span> / PLAYEARN</div><h1>Правила платформы</h1><p className="legal-lead">Документ находится в подготовке.</p><div className="legal-content"><h2>Текущее состояние</h2><p>PlayEarn находится в разработке. Партнёрские задания, финансовый учёт и выплаты пока недоступны. До запуска необходимо опубликовать полные правила и условия использования после юридической проверки.</p><p>Платформа не предполагает фиктивных регистраций, поддельных отзывов, накруток или обхода правил рекламодателей.</p><Link href="/faq">Вернуться к вопросам и ответам →</Link></div></div>;
}
