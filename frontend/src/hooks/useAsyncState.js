import { useState } from "react";

export function useAsyncState(initialValue = false) {
  const [loading, setLoading] = useState(initialValue);

  async function run(action) {
    setLoading(true);
    try {
      return await action();
    } finally {
      setLoading(false);
    }
  }

  return { loading, run };
}
