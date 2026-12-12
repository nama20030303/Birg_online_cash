import Link from "next/link";
export default function PrivacyPage() {
  return <div className="legal-page"><div className="section-kicker"><span>ИНФОРМАЦИЯ</span> / PLAYEARN</div><h1>Конфиденциальность</h1><p className="legal-lead">Документ находится в подготовке.</p><div className="legal-content"><h2>Текущее состояние</h2><p>Политика обработки персональных данных ещё не подготовлена. Перед запуском необходимо описать обработку данных, сроки хранения, права пользователей и провести юридическую проверку.</p><p>Пожалуйста, не используйте реальные персональные данные или пароли при тестировании версии в разработке.</p><Link href="/faq">Вернуться к вопросам и ответам →</Link></div></div>;
}
