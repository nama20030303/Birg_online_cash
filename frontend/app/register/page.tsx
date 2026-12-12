"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { api } from "@/lib/api";
export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [ref, setRef] = useState("");
  const [msg, setMsg] = useState(""); const [busy, setBusy] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setMsg(""); setBusy(true);
    try { await api.post("/auth/register", { email, password, referral_code: ref || undefined }); setMsg("Аккаунт создан. Подтверждение email пока не работает. Переходим ко входу…"); setTimeout(()=>router.push("/login"), 1600); }
    catch (err: any) { setMsg(typeof err?.response?.data?.detail === "string" && err.response.status !== 503 ? err.response.data.detail : "Не удалось создать аккаунт. Сервис может быть недоступен в режиме просмотра."); }
    finally { setBusy(false); }
  };
  return <div className="auth-layout"><div className="auth-intro"><div className="section-kicker"><span>PLAYEARN</span> / НОВЫЙ АККАУНТ</div><h1>Начните с<br/><em>интереса.</em></h1><p>Будущие возможности платформы — в одном пространстве.</p><div className="auth-intro-note">Платформа находится в разработке. Для тестирования не используйте реальные данные.</div></div><div className="auth-card"><div className="auth-card-heading"><span>НОВЫЙ АККАУНТ</span><h2>Регистрация</h2><p>Создайте тестовый аккаунт.</p></div><form onSubmit={submit} className="auth-form"><label>Электронная почта<input type="email" autoComplete="email" placeholder="name@example.com" value={email} onChange={e=>setEmail(e.target.value)} required /></label><label>Пароль<input type="password" autoComplete="new-password" minLength={8} maxLength={72} placeholder="Не менее 8 символов" value={password} onChange={e=>setPassword(e.target.value)} required /></label><label>Реферальный код <span className="optional">необязательно</span><input placeholder="Введите код" value={ref} onChange={e=>setRef(e.target.value)} /></label>{msg && <p className="form-error" role="status">{msg}</p>}<button className="auth-submit" disabled={busy}>{busy ? "Создаём…" : "Создать аккаунт"} <ArrowRight size={18}/></button></form><div className="auth-switch">Уже есть аккаунт? <Link href="/login">Войти <ArrowRight size={14}/></Link></div></div></div>;
}
