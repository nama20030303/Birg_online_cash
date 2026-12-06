"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [ref, setRef] = useState("");
  const [msg, setMsg] = useState("");
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/auth/register", { email, password, referral_code: ref || undefined });
      setMsg("Регистрация успешна. Войдите в аккаунт.");
      setTimeout(()=>router.push("/login"), 1200);
    } catch (err: any) { setMsg(err?.response?.data?.detail || "Ошибка регистрации"); }
  };
  return (
    <div className="max-w-md mx-auto bg-white dark:bg-slate-900 rounded-2xl p-8 shadow-sm">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Регистрация</h1>
      <form onSubmit={submit} className="mt-6 space-y-4">
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} required />
        <input type="password" className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Пароль (мин. 8 символов)" value={password} onChange={e=>setPassword(e.target.value)} required />
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Реферальный код (необязательно)" value={ref} onChange={e=>setRef(e.target.value)} />
        {msg && <p className="text-sm text-slate-600 dark:text-slate-300">{msg}</p>}
        <button className="w-full py-3 rounded-full bg-brand text-white font-semibold">Создать аккаунт</button>
      </form>
    </div>
  );
}
