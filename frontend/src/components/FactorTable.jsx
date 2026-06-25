import { FACTORS } from "../constants";
import styles from "./FactorTable.module.css";

export default function FactorTable({ factors }) {
  return (
    <div className={styles.wrap}>
      <h2 className={styles.title}>Life factors</h2>
      <table className={styles.table}>
        <thead>
          <tr>
            <th>Factor</th>
            <th>Mother</th>
            <th>Father</th>
            <th>Total</th>
            <th>Higher</th>
          </tr>
        </thead>
        <tbody>
          {FACTORS.map((f) => {
            const row = factors?.[f];
            if (!row) return null;
            const m = +row.mother, fa = +row.father;
            const higher = m >= fa ? "Mother" : "Father";
            return (
              <tr key={f}>
                <td className={styles.factorName}>{f}</td>
                <td className={styles.mother}>{m.toFixed(3)}</td>
                <td className={styles.father}>{fa.toFixed(3)}</td>
                <td className={styles.total}>{(m + fa).toFixed(3)}</td>
                <td>
                  <span className={`${styles.pill} ${higher === "Mother" ? styles.pillMother : styles.pillFather}`}>
                    {higher}
                  </span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
