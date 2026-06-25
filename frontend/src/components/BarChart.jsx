import {
  BarChart as ReBarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { FACTORS } from "../constants";
import styles from "./BarChart.module.css";

export default function BarChart({ factors }) {
  const chartData = FACTORS.filter((f) => factors?.[f]).map((f) => ({
    name: f.replace(" ", "\n"),
    shortName: f.split(" ").map((w) => w[0]).join(""),
    Mother: +factors[f].mother,
    Father: +factors[f].father,
    fullName: f,
  }));

  return (
    <div className={styles.wrap}>
      <h2 className={styles.title}>Factor comparison</h2>
      <ResponsiveContainer width="100%" height={280}>
        <ReBarChart data={chartData} barCategoryGap="28%">
          <CartesianGrid strokeDasharray="3 3" stroke="#2C2450" vertical={false} />
          <XAxis
            dataKey="shortName"
            tick={{ fill: "#7B6FA0", fontSize: 11, fontFamily: "JetBrains Mono" }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: "#7B6FA0", fontSize: 11, fontFamily: "JetBrains Mono" }}
            axisLine={false}
            tickLine={false}
            width={44}
          />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(127,119,221,0.07)" }} />
          <Legend
            wrapperStyle={{ fontSize: 12, color: "#7B6FA0", paddingTop: 12 }}
            formatter={(v) => (
              <span style={{ color: v === "Mother" ? "#D4537E" : "#378ADD" }}>{v}</span>
            )}
          />
          <Bar dataKey="Mother" fill="#D4537E" radius={[4, 4, 0, 0]} />
          <Bar dataKey="Father" fill="#378ADD" radius={[4, 4, 0, 0]} />
        </ReBarChart>
      </ResponsiveContainer>
    </div>
  );
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className={styles.tooltip}>
      <p className={styles.tooltipLabel}>{payload[0]?.payload?.fullName}</p>
      {payload.map((p) => (
        <p key={p.name} style={{ color: p.fill }}>
          {p.name}: <strong>{p.value.toFixed(3)}</strong>
        </p>
      ))}
    </div>
  );
}
