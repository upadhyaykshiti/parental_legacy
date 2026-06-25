import {
  PieChart as RePieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import styles from "./PieChart.module.css";

const COLORS = ["#D4537E", "#378ADD"];

export default function PieChart({ motherTotal, fatherTotal }) {
  const pieData = [
    { name: "Mother", value: motherTotal },
    { name: "Father", value: fatherTotal },
  ];

  return (
    <div className={styles.wrap}>
      <h2 className={styles.title}>Contribution split</h2>
      <ResponsiveContainer width="100%" height={220}>
        <RePieChart>
          <Pie
            data={pieData}
            cx="50%"
            cy="50%"
            innerRadius={55}
            outerRadius={90}
            paddingAngle={3}
            dataKey="value"
          >
            {pieData.map((_, i) => (
              <Cell key={i} fill={COLORS[i]} />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
        </RePieChart>
      </ResponsiveContainer>

      <div className={styles.legend}>
        <LegendItem color="#D4537E" label="Mother" value={motherTotal} />
        <LegendItem color="#378ADD" label="Father" value={fatherTotal} />
      </div>
    </div>
  );
}

function LegendItem({ color, label, value }) {
  return (
    <div className={styles.legendItem}>
      <span className={styles.dot} style={{ background: color }} />
      <span className={styles.legendLabel}>{label}</span>
      <span className={styles.legendVal} style={{ color }}>{value.toFixed(3)}</span>
    </div>
  );
}

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const { name, value } = payload[0];
  return (
    <div className={styles.tooltip}>
      <p style={{ color: name === "Mother" ? "#D4537E" : "#378ADD" }}>
        {name}: <strong>{value.toFixed(3)}</strong>
      </p>
    </div>
  );
}
