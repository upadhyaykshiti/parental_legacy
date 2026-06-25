import { useState, useCallback } from "react";
import { API } from "../constants";

export function useGenerate() {
  const [data, setData]     = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]   = useState(null);

  const generate = useCallback(async (birthDate) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ birthDate }),
      });
      if (!res.ok) {
        const e = await res.json();
        throw new Error(e.detail || "Request failed");
      }
      setData(await res.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  return { data, loading, error, generate };
}
