"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { api, saveTokens } from "@/lib/api";
export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const r = await api.post("/auth/login", { email, password });
      saveTokens(r.data.access_token, r.data.refresh_token);
      router.push("/dashboard");
    } catch { setError("Неверный email или пароль"); }
  };
  return (
    <div className="max-w-md mx-auto bg-white dark:bg-slate-900 rounded-2xl p-8 shadow-sm">
      <h1 className="text-2xl font-bold text-navy dark:text-white">Вход</h1>
      <form onSubmit={submit} className="mt-6 space-y-4">
        <input className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} required />
        <input type="password" className="w-full border rounded-xl px-4 py-3 dark:bg-slate-800" placeholder="Пароль" value={password} onChange={e=>setPassword(e.target.value)} required />
        {error && <p className="text-red-500 text-sm">{error}</p>}
        <button className="w-full py-3 rounded-full bg-brand text-white font-semibold">Войти</button>
      </form>
    </div>
  );
}
