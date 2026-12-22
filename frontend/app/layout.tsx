import "./globals.css";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
export const metadata = { title: "PlayEarn — пространство возможностей", description: "PlayEarn — платформа заданий и вознаграждений в разработке." };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="ru" suppressHydrationWarning><body>
    <Navbar />
    <div role="status" className="development-bar"><span className="status-dot"/> Платформа в разработке <span className="development-separator">/</span> Задания, начисления и выплаты пока недоступны</div>
    <main className="site-main">{children}</main>
    <Footer />
  </body></html>;
}
