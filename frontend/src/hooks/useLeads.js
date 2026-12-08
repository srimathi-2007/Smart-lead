import { useCallback, useEffect, useState } from 'react';
import { leadService } from '../services/leadService';

export function useLeads(initialParams = {}) {
  const [params, setParams] = useState({
    page: 1,
    page_size: 15,
    sort_by: 'score_desc',
    search: '',
    lead_category: '',
    lead_source: '',
    sales_status: '',
    ...initialParams,
  });
  const [data, setData] = useState({ items: [], total: 0, page: 1, page_size: 15, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchLeads = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const cleanParams = Object.fromEntries(
        Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined)
      );
      const res = await leadService.listLeads(cleanParams);
      setData(res);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load leads.');
    } finally {
      setLoading(false);
    }
  }, [params]);

  useEffect(() => {
    fetchLeads();
  }, [fetchLeads]);

  const updateFilters = (patch) => {
    setParams((prev) => ({ ...prev, ...patch, page: patch.page ?? 1 }));
  };

  return {
    ...data,
    params,
    loading,
    error,
    refresh: fetchLeads,
    updateFilters,
  };
}
