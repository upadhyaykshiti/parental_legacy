import styles from "./StatsRow.module.css";

export default function StatsRow({ data }) {
  const valid = Math.abs(data.grand_total - 100) < 0.002;

  return (
    <div className={styles.row}>
      <Stat value={data.mother_total.toFixed(3)} label="Mother"      color="mother" />
      <Stat value={data.father_total.toFixed(3)} label="Father"      color="father" />
      <Stat value={data.grand_total.toFixed(3)}  label="Grand total" color="gold"   />
      <Stat value={valid ? "✓ Valid" : "✗ Off"}  label="Sum = 100?"  color={valid ? "ok" : "err"} />
    </div>
  );
}

function Stat({ value, label, color }) {
  return (
    <div className={styles.card}>
      <span className={`${styles.value} ${styles[color]}`}>{value}</span>
      <span className={styles.label}>{label}</span>
    </div>
  );
}
