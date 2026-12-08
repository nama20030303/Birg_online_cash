import Link from "next/link";
import { ArrowDown, ArrowRight, ArrowUpRight, Check, CircleHelp, Clock3, Compass, FileCheck2, Gamepad2, Layers2, MessageSquareText, Play, ShieldCheck, Smartphone, Sparkles } from "lucide-react";

const categories = [
  {number:"01", title:"Опросы", description:"Делитесь мнением о продуктах и сервисах.", Icon: MessageSquareText},
  {number:"02", title:"Приложения", description:"Знакомьтесь с новыми цифровыми продуктами.", Icon: Smartphone},
  {number:"03", title:"Игры", description:"Исследуйте игровые задания от партнёров.", Icon: Gamepad2},
  {number:"04", title:"Микрозадания", description:"Находите небольшие задачи на каждый день.", Icon: Layers2},
];
const steps = [
  {n:"01", title:"Выберите задание", desc:"Изучите доступные предложения и условия участия."},
  {n:"02", title:"Выполните условия", desc:"Следуйте инструкции на стороне партнёра."},
  {n:"03", title:"Дождитесь проверки", desc:"Вознаграждение возможно только после подтверждения партнёра."},
];
export default function Home() {
  return <div className="landing">
    <section className="hero" aria-labelledby="hero-title">
      <div className="hero-copy">
        <div className="eyebrow"><span className="eyebrow-dot"/> БОЛЬШЕ ВОЗМОЖНОСТЕЙ В ОДНОМ МЕСТЕ</div>
        <h1 id="hero-title">Время для<br/><span>полезных</span><br/>действий<span className="hero-period">.</span></h1>
        <p className="hero-description">Опросы, приложения и другие задания от партнёров — в одном понятном пространстве.</p>
        <div className="hero-actions"><Link href="/tasks" className="button-primary">Посмотреть задания <ArrowUpRight size={19}/></Link><Link href="/#how-it-works" className="button-text">Как это работает <ArrowDown size={16}/></Link></div>
        <div className="hero-footnote"><span className="hero-footnote-line"/>Проект в разработке. Партнёрские предложения пока недоступны.</div>
      </div>
      <div className="hero-art" aria-label="Иллюстрация интерфейса PlayEarn">
        <div className="art-grid" aria-hidden="true"/>
        <div className="art-topline"><span>PLAYEARN / ОБЗОР</span><span>01 — 03</span></div>
        <div className="art-orbit orbit-one" aria-hidden="true"/><div className="art-orbit orbit-two" aria-hidden="true"/>
        <div className="art-card">
          <div className="art-card-top"><span className="art-card-brand"><span className="art-brand-icon"><Play size={12} fill="currentColor"/></span> playearn.</span><span className="art-card-dots">•••</span></div>
          <div className="art-card-label">ВАШЕ ПРОСТРАНСТВО</div>
          <div className="art-card-title">Действуйте<br/>в своём ритме<span>.</span></div>
          <div className="art-card-bottom"><div className="art-card-icon"><ArrowUpRight size={20}/></div><span>Идеи. Действия.<br/>Новые возможности.</span></div>
        </div>
        <div className="art-float art-float-one"><span className="float-icon"><Compass size={19}/></span><span><small>КАТЕГОРИИ</small><strong>Найдите своё</strong></span><ArrowUpRight className="float-arrow" size={17}/></div>
        <div className="art-float art-float-two"><span className="float-check"><Check size={16}/></span><span><small>ПРОЗРАЧНЫЙ ПРОЦЕСС</small><strong>Проверка партнёром</strong></span></div>
        <div className="art-caption"><span>МАКЕТ ИНТЕРФЕЙСА</span><span>PLAYEARN ©</span></div>
      </div>
    </section>

    <div className="principles-strip"><span><Sparkles size={16}/> Разные форматы заданий</span><span><ShieldCheck size={16}/> Подтверждение партнёром</span><span><Clock3 size={16}/> В удобное для вас время</span></div>

    <section className="section categories-section" id="categories">
      <div className="section-heading"><div><div className="section-kicker"><span>01</span> ВОЗМОЖНОСТИ</div><h2>Разные интересы.<br/><em>Одна платформа.</em></h2></div><p>Выбирайте формат, который подходит именно вам. Доступность предложений зависит от партнёров.</p></div>
      <div className="category-grid">{categories.map(({number,title,description,Icon})=><article className="category-card" key={number}><div className="category-top"><span className="category-icon"><Icon size={23} strokeWidth={1.6}/></span><span className="category-number">{number} / 04</span></div><div><h3>{title}</h3><p>{description}</p></div><ArrowUpRight className="category-arrow" size={18}/></article>)}</div>
      <div className="section-bottom"><span>Новые форматы появятся по мере подключения партнёров.</span><Link href="/tasks">Все задания <ArrowRight size={17}/></Link></div>
    </section>

    <section className="section how-section" id="how-it-works">
      <div className="how-intro"><div className="section-kicker"><span>02</span> КАК ЭТО РАБОТАЕТ</div><h2>Всё просто.<br/><em>И по делу.</em></h2><p>Прозрачный процесс — от выбора задания до проверки результата.</p><Link className="small-link" href="/faq">Подробнее в вопросах и ответах <ArrowUpRight size={16}/></Link></div>
      <div className="steps-list">{steps.map(step=><article className="step" key={step.n}><span className="step-number">{step.n}</span><div><h3>{step.title}</h3><p>{step.desc}</p></div><ArrowUpRight size={19} className="step-arrow"/></article>)}</div>
    </section>

    <section className="trust-section"><div className="trust-icon"><FileCheck2 size={24}/></div><div><div className="section-kicker"><span>03</span> ВАЖНО ЗНАТЬ</div><h2>Честно о вознаграждениях.</h2><p>Доход не гарантирован. Начисления возможны только после подтверждения выполнения партнёром. Сейчас интеграции, финансовый учёт и выплаты находятся в разработке.</p></div><Link href="/faq" className="trust-link"><CircleHelp size={17}/> Частые вопросы <ArrowUpRight size={16}/></Link></section>

    <section className="closing-section"><div><span className="closing-kicker">ПРОСТРАНСТВО ДЛЯ ВОЗМОЖНОСТЕЙ</span><h2>Здесь всё начинается<br/><em>с вашего интереса.</em></h2><p>Изучите платформу и узнайте, как она будет работать.</p><Link href="/tasks" className="closing-button">Посмотреть задания <ArrowUpRight size={18}/></Link></div><div className="closing-symbol" aria-hidden="true"><span>p</span><ArrowUpRight size={82}/></div></section>
  </div>;
}
