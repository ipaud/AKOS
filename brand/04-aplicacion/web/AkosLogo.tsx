import { LETTERS } from "@/lib/board-maps";

interface Props {
  variant?: "lockup" | "symbol";
  className?: string;
  /** Alto en píxeles: mejor un múltiplo de 8. */
  size?: number;
}

/** El logo en casillas. Por debajo de 64 px va sin huecos, que es como se lee. */
export function AkosLogo({ variant = "lockup", className = "", size = 24 }: Props) {
  const letters = variant === "symbol" ? "A" : "AKOS";
  const side = size < 64 ? 12 : 10.4;
  const gap = (12 - side) / 2;
  const d = [...letters]
    .flatMap((c, n) =>
      LETTERS[c as keyof typeof LETTERS].flatMap((row, j) =>
        [...row].flatMap((cell, i) =>
          cell === "X"
            ? [`M${(n * 9 + i) * 12 + gap} ${j * 12 + gap}h${side}v${side}h-${side}z`]
            : [],
        ),
      ),
    )
    .join("");
  return (
    <svg
      role="img"
      aria-label="AKOS"
      height={size}
      viewBox={`0 0 ${letters.length * 108 - 12} 96`}
      fill="currentColor"
      className={`text-foreground ${className}`}
    >
      <path d={d} />
    </svg>
  );
}
