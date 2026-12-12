"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { api, saveTokens } from "@/lib/api";
export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState(""); const [password, setPassword] = useState("");
  const [error, setError] = useState(""); const [busy, setBusy] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setError(""); setBusy(true);
    try { const r = await api.post("/auth/login", { email, password }); saveTokens(r.data.access_token, r.data.refresh_token); router.push("/dashboard"); }
    catch (err: any) { setError(err?.response?.status === 401 ? "Неверный email или пароль." : "Не удалось войти. Сервис может быть недоступен в режиме просмотра."); }
    finally { setBusy(false); }
  };
  return <div className="auth-layout"><div className="auth-intro"><div className="section-kicker"><span>PLAYEARN</span> / ЛИЧНЫЙ КАБИНЕТ</div><h1>Рады видеть<br/><em>вас снова.</em></h1><p>Все ваши действия и возможности — в одном месте.</p><div className="auth-intro-note">Платформа находится в разработке. Для тестирования не используйте реальные данные.</div></div><div className="auth-card"><div className="auth-card-heading"><span>ВАШ АККАУНТ</span><h2>Вход</h2><p>Введите данные, чтобы продолжить.</p></div><form onSubmit={submit} className="auth-form"><label>Электронная почта<input type="email" autoComplete="email" placeholder="name@example.com" value={email} onChange={e=>setEmail(e.target.value)} required /></label><label>Пароль<input type="password" autoComplete="current-password" placeholder="Введите пароль" value={password} onChange={e=>setPassword(e.target.value)} required /></label>{error && <p className="form-error" role="alert">{error}</p>}<button className="auth-submit" disabled={busy}>{busy ? "Входим…" : "Войти"} <ArrowRight size={18}/></button></form><div className="auth-switch">Ещё нет аккаунта? <Link href="/register">Создать аккаунт <ArrowRight size={14}/></Link></div></div></div>;
}
