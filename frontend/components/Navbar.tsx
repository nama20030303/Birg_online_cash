"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import Logo from "./Logo";
export default function Navbar() {
  const [dark, setDark] = useState(false);
  const [authed, setAuthed] = useState(false);
  useEffect(() => {
    setAuthed(!!localStorage.getItem("access_token"));
    const d = localStorage.getItem("theme") === "dark";
    setDark(d);
    document.documentElement.classList.toggle("dark", d);
  }, []);
  const toggle = () => {
    const v = !dark;
    setDark(v);
    localStorage.setItem("theme", v ? "dark" : "light");
    document.documentElement.classList.toggle("dark", v);
  };
  return (
    <header className="sticky top-0 z-40 bg-white/90 dark:bg-slate-900/90 backdrop-blur border-b border-slate-200 dark:border-slate-800">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
        <Link href="/"><Logo /></Link>
        <nav className="hidden md:flex gap-6 text-sm font-medium text-slate-700 dark:text-slate-200">
          <Link href="/tasks">Задания</Link>
          <Link href="/dashboard">Кабинет</Link>
          <Link href="/balance">Баланс</Link>
          <Link href="/referrals">Рефералы</Link>
          <Link href="/support">Поддержка</Link>
          <Link href="/faq">FAQ</Link>
        </nav>
        <div className="flex items-center gap-3">
          <button onClick={toggle} className="px-3 py-1.5 rounded-full border border-slate-300 dark:border-slate-700 text-sm">{dark ? "☀️" : "🌙"}</button>
          {authed ? <Link href="/dashboard" className="px-4 py-2 rounded-full bg-brand text-white text-sm font-semibold">Кабинет</Link> : <><Link href="/login" className="text-sm font-medium">Войти</Link><Link href="/register" className="px-4 py-2 rounded-full bg-brand text-white text-sm font-semibold">Регистрация</Link></>}
        </div>
      </div>
    </header>
  );
}
