import { useState } from "react";
import styles from "./DateForm.module.css";

export default function DateForm({ onSubmit, loading }) {
  // const [date, setDate] = useState("1995-04-12");

  // const day   = date ? new Date(date + "T12:00:00").getDate() : null;
  // const isOdd = day !== null && day % 2 === 1;
  const [date, setDate] = useState("");

  const day = date
  ? new Date(date + "T12:00:00").getDate()
  : null;

  const isOdd = day !== null && day % 2 === 1;

  function handleSubmit(e) {
    e.preventDefault();
    if (date) onSubmit(date);
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <div className={styles.inputRow}>
        <label htmlFor="birth-date" className={styles.label}>
          Birth date
        </label>
        <input
          id="birth-date"
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          className={styles.input}
          required
        />
        <button type="submit" className={styles.btn} disabled={loading}>
          {loading ? <span className={styles.spinner} /> : "Generate →"}
        </button>
      </div>

      {day && (
        <p className={`${styles.hint} ${isOdd ? styles.hintMother : styles.hintFather}`}>
          Day {day} · {isOdd ? "Odd — mother values will lead" : "Even — father values will lead"}
        </p>
      )}
    </form>
  );
}
