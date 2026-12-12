"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowUpRight, Menu, Moon, Sun, X } from "lucide-react";
import Logo from "./Logo";

export default function Navbar() {
  const [dark, setDark] = useState(false);
  const [authed, setAuthed] = useState(false);
  const [menu, setMenu] = useState(false);
  useEffect(() => {
    setAuthed(!!localStorage.getItem("access_token"));
    const saved = localStorage.getItem("theme") === "dark";
    setDark(saved);
    document.documentElement.classList.toggle("dark", saved);
  }, []);
  function toggleTheme() {
    const next = !dark;
    setDark(next);
    localStorage.setItem("theme", next ? "dark" : "light");
    document.documentElement.classList.toggle("dark", next);
  }
  return (
    <header className="site-header">
      <div className="site-header-inner">
        <Logo />
        <nav className="desktop-nav" aria-label="Основная навигация">
          <Link href="/#how-it-works">Как это работает</Link>
          <Link href="/tasks">Задания</Link>
          <Link href="/faq">Вопросы и ответы</Link>
        </nav>
        <div className="header-actions">
          <button className="theme-toggle" type="button" onClick={toggleTheme} aria-label={dark ? "Включить светлую тему" : "Включить тёмную тему"}>{dark ? <Sun size={18}/> : <Moon size={18}/>}</button>
          <Link className="header-login" href={authed ? "/dashboard" : "/login"}>{authed ? "Кабинет" : "Войти"}</Link>
          <Link className="header-cta" href={authed ? "/dashboard" : "/register"}>{authed ? "Личный кабинет" : "Создать аккаунт"}<ArrowUpRight size={15}/></Link>
          <button className="menu-toggle" type="button" aria-label={menu ? "Закрыть меню" : "Открыть меню"} aria-expanded={menu} aria-controls="mobile-menu" onClick={() => setMenu(!menu)}>{menu ? <X size={22}/> : <Menu size={22}/>}</button>
        </div>
      </div>
      {menu && <nav id="mobile-menu" className="mobile-nav" aria-label="Мобильная навигация" onClick={() => setMenu(false)}>
        <Link href="/#how-it-works">Как это работает <ArrowUpRight size={16}/></Link>
        <Link href="/tasks">Задания <ArrowUpRight size={16}/></Link>
        <Link href="/faq">Вопросы и ответы <ArrowUpRight size={16}/></Link>
        <Link href={authed ? "/dashboard" : "/login"}>{authed ? "Кабинет" : "Войти"} <ArrowUpRight size={16}/></Link>
        <Link href={authed ? "/dashboard" : "/register"}>{authed ? "Личный кабинет" : "Создать аккаунт"} <ArrowUpRight size={16}/></Link>
      </nav>}
    </header>
  );
}
