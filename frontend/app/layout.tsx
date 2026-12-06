import "./globals.css";
import Navbar from "@/components/Navbar";
export const metadata = { title: "PlayEarn — заработок на заданиях", description: "PlayEarn: задания, опросы, видео и вывод USDT." };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <body className="bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 min-h-screen">
        <Navbar />
        <div role="status" className="bg-amber-100 text-amber-950 px-4 py-3 text-center text-sm">Версия в разработке: реальные задания, начисления и вывод средств отключены. Не вводите реальные данные.</div>
        <main className="max-w-6xl mx-auto px-4 py-8">{children}</main>
        <footer className="border-t border-slate-200 dark:border-slate-800 mt-12 py-8 text-center text-sm text-slate-500">
          <p>© 2026 PlayEarn. Правила · Политика конфиденциальности · FAQ</p>
        </footer>
      </body>
    </html>
  );
}
