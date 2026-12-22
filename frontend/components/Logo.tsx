import Link from "next/link";

export default function Logo() {
  return (
    <Link href="/" className="logo" aria-label="PlayEarn — на главную">
      <span className="logo-mark" aria-hidden="true"><svg viewBox="0 0 40 40" fill="none"><path d="M12 10.5h9.3c5.1 0 8.2 2.8 8.2 7.2 0 4.3-3.1 7.1-8.2 7.1h-4.1v5.7H12v-20Zm5.2 4.6v5.2h3.7c2.1 0 3.3-1 3.3-2.6s-1.2-2.6-3.3-2.6h-3.7Z" fill="currentColor"/><path d="m25.5 26.5 3.3 3.2 5.2-6" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round" strokeLinejoin="round"/></svg></span>
      <span className="logo-word">play<span>earn</span><i>.</i></span>
    </Link>
  );
}
