import { useGenerate } from "./hooks/useGenerate";
import DateForm    from "./components/DateForm";
import StatsRow    from "./components/StatsRow";
import BarChart    from "./components/BarChart";
import PieChart    from "./components/PieChart";
import FactorTable from "./components/FactorTable";
import styles      from "./App.module.css";

export default function App() {
  const { data, loading, error, generate } = useGenerate();

  const factors = data?.factors ?? data?.comparison ?? null;

  return (
    <div className={styles.root}>
      {/* ── Header ── */}
      <header className={styles.header}>
        <div className={styles.logo}>☯</div>
        <div>
          <h1 className={styles.heading}>Parental Legacy</h1>
          <p className={styles.sub}>Life factor analysis by birth date</p>
        </div>
      </header>

      {/* ── Input ── */}
      <section className={styles.card}>
        <DateForm onSubmit={generate} loading={loading} />
        {error && <p className={styles.error}>⚠ {error}</p>}
      </section>

      {/* ── Results ── */}
      {data && factors && (
        <>
          <StatsRow data={data} />

          <div className={styles.charts}>
            <BarChart factors={factors} />
            <PieChart
              motherTotal={data.mother_total}
              fatherTotal={data.father_total}
            />
          </div>

          <FactorTable factors={factors} />
        </>
      )}

      {/* ── Empty state ── */}
      {!data && !loading && (
        <div className={styles.empty}>
          <span className={styles.emptyIcon}>🌀</span>
          <p>Enter a birth date above to generate the analysis.</p>
        </div>
      )}
    </div>
  );
}
