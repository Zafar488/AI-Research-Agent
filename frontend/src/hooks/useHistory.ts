import { useCallback, useEffect, useState } from "react";
import { api, extractErrorMessage } from "@/services/api";
import type { HistoryItem } from "@/types";

export function useHistory() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchHistory = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await api.getHistory();
      setItems(response.data.items);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const deleteItem = useCallback(async (id: string) => {
    await api.deleteHistoryRecord(id);
    setItems((prev) => prev.filter((item) => item.id !== id));
  }, []);

  return { items, isLoading, error, refetch: fetchHistory, deleteItem };
}
