"use client";
import { motion } from "framer-motion";
import { ExternalLink, Target } from "lucide-react";
import { site } from "@/lib/site";
import { useLang, useLive, useSiteData } from "./providers";
import { BrandIcon, CountUp, Reveal, Section, fmt } from "./ui";

/** Next round milestone above the current count (13,450 → 15,000; 15,000 → 20,000). */
function nextGoal(n: number) {
  const step = n < 10_000 ? 1_000 : n < 50_000 ? 5_000 : n < 100_000 ? 10_000 : 50_000;
  return (Math.floor(n / step) + 1) * step;
}

export function Goal() {
  const { t, lang } = useLang();
  const live = useLive();
  const followers = live.followers ?? site.followersFallback;
  const { goalTarget } = useSiteData();
  const auto = nextGoal(followers);
  // a goal set in the dashboard wins while it's still ahead of the current count
  const goal = goalTarget > followers ? goalTarget : auto;
  const autoPrev = auto - (auto <= 10_000 ? 1_000 : auto <= 50_000 ? 5_000 : auto <= 100_000 ? 10_000 : 50_000);
  const prev = goal === auto ? autoPrev : Math.min(autoPrev, Math.floor(followers / 1000) * 1000);
  const pct = Math.max(4, Math.min(100, ((followers - prev) / (goal - prev)) * 100));
  const left = goal - followers;

  return (
    <Section id="goal" kicker={t.goal.kicker} title={t.goal.title} lead={t.goal.lead}>
      <Reveal>
        <div className="glass goal-card relative overflow-hidden p-6 sm:p-8 md:p-10">
          <div className="pointer-events-none absolute -bottom-24 start-[-10%] h-64 w-64 rounded-full bg-accent opacity-10 blur-[90px]" aria-hidden />
          <div className="relative flex flex-wrap items-end justify-between gap-6">
            <div>
              <p className="flex items-center gap-2 text-sm font-semibold text-zinc-400">
                <BrandIcon id="kick" className="h-4 w-4 text-kick" /> {t.goal.followers}
              </p>
              <p className="mt-2 font-display text-5xl font-bold leading-none text-white tabular-nums sm:text-6xl md:text-7xl" dir="ltr">
                <CountUp value={followers} lang={lang} />
              </p>
            </div>
            <div className="text-end">
              <p className="flex items-center justify-end gap-2 text-sm font-semibold text-zinc-400">
                <Target className="h-4 w-4 text-neon" aria-hidden /> {t.goal.title}
              </p>
              <p className="mt-2 font-display text-3xl font-bold leading-none text-neon tabular-nums sm:text-4xl" dir="ltr">{fmt(goal, lang)}</p>
            </div>
          </div>

          <div
            className="goal-track relative mt-8"
            role="progressbar"
            aria-valuemin={prev}
            aria-valuemax={goal}
            aria-valuenow={followers}
            aria-label={`${t.goal.title}: ${fmt(followers, lang)} / ${fmt(goal, lang)}`}
          >
            <motion.div
              className="goal-fill"
              initial={{ width: "0%" }}
              whileInView={{ width: `${pct}%` }}
              viewport={{ once: true, margin: "0px 0px -10% 0px" }}
              transition={{ duration: 1.8, ease: [0.2, 0.8, 0.2, 1], delay: 0.2 }}
            >
              <span className="goal-spark" aria-hidden />
            </motion.div>
          </div>
          <div className="mt-3 flex justify-between text-xs font-semibold text-zinc-500 tabular-nums">
            <span>{fmt(prev, lang)}</span>
            <span>{fmt(goal, lang)}</span>
          </div>

          <div className="mt-7 flex flex-wrap items-center justify-between gap-4">
            <p className="text-lg text-zinc-300">
              {t.goal.left} <b className="font-display text-white tabular-nums">{fmt(left, lang)}</b> {t.goal.toGo} <b className="font-display text-neon tabular-nums">{fmt(goal, lang)}</b>
            </p>
            <a href={site.kickUrl} target="_blank" rel="noopener" className="btn-primary btn-lg">
              <BrandIcon id="kick" className="h-4 w-4" />
              {t.goal.follow}
              <ExternalLink className="h-4 w-4 opacity-70" aria-hidden />
            </a>
          </div>
        </div>
      </Reveal>
    </Section>
  );
}
