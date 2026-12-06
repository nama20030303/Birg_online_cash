export default function Logo() {
  return (
    <div className="flex items-center gap-2">
      <svg width="32" height="32" viewBox="0 0 32 32" fill="none" aria-label="PlayEarn logo">
        <rect width="32" height="32" rx="8" fill="#16a34a"/>
        <path d="M10 9h12v4h-4v10h-4V13h-4V9z" fill="white"/>
        <circle cx="22" cy="22" r="3" fill="white" opacity="0.9"/>
      </svg>
      <span className="text-xl font-bold text-navy dark:text-white">Play<span className="text-brand">Earn</span></span>
    </div>
  );
}
