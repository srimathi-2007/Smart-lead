import { useState } from 'react';
import { Plus } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import LeadFilters from '../components/leads/LeadFilters';
import LeadTable from '../components/leads/LeadTable';
import LeadForm from '../components/leads/LeadForm';
import Pagination from '../components/common/Pagination';
import Modal from '../components/common/Modal';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { useLeads } from '../hooks/useLeads';
import { leadService } from '../services/leadService';

export default function Leads() {
  const { items, total, page, total_pages, params, loading, error, refresh, updateFilters } = useLeads();
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingLead, setEditingLead] = useState(null);
  const [deletingLead, setDeletingLead] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState({ type: '', message: '' });

  const handleCreate = async (payload) => {
    setSubmitting(true);
    try {
      await leadService.createLead(payload);
      setShowAddModal(false);
      setFeedback({ type: 'success', message: 'New lead added and scored by SmartLead AI.' });
      refresh();
    } catch (err) {
      setFeedback({ type: 'error', message: err.response?.data?.detail || 'Failed to create lead.' });
    } finally {
      setSubmitting(false);
    }
  };

  const handleUpdate = async (payload) => {
    if (!editingLead) return;
    setSubmitting(true);
    try {
      await leadService.updateLead(editingLead.id, payload);
      setEditingLead(null);
      setFeedback({ type: 'success', message: 'Lead updated and re-scored.' });
      refresh();
    } catch (err) {
      setFeedback({ type: 'error', message: err.response?.data?.detail || 'Failed to update lead.' });
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async () => {
    if (!deletingLead) return;
    setSubmitting(true);
    try {
      await leadService.deleteLead(deletingLead.id);
      setDeletingLead(null);
      setFeedback({ type: 'success', message: 'Lead record deleted.' });
      refresh();
    } catch (err) {
      setFeedback({ type: 'error', message: err.response?.data?.detail || 'Failed to delete lead.' });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <DashboardLayout title="Lead Management">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-900">All Prospective Student Leads</h2>
          <p className="text-sm text-slate-500">Search, filter, prioritize, and manage historical &amp; live CRM leads.</p>
        </div>
        <button
          type="button"
          onClick={() => setShowAddModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700 shadow-sm"
        >
          <Plus className="w-4 h-4" />
          Add New Lead
        </button>
      </div>

      <Notification
        type={feedback.type || 'info'}
        message={feedback.message || error}
        onClose={() => setFeedback({ type: '', message: '' })}
      />

      <LeadFilters params={params} onChange={updateFilters} />

      <div className="card-surface overflow-hidden">
        {loading ? (
          <Loader message="Fetching leads..." />
        ) : (
          <>
            <LeadTable
              leads={items}
              onEdit={(lead) => setEditingLead(lead)}
              onDelete={(lead) => setDeletingLead(lead)}
            />
            <Pagination
              page={page}
              totalPages={total_pages}
              total={total}
              onPageChange={(nextPage) => updateFilters({ page: nextPage })}
            />
          </>
        )}
      </div>

      <Modal isOpen={showAddModal} onClose={() => setShowAddModal(false)} title="Add New Prospective Student Lead">
        <LeadForm onSubmit={handleCreate} onCancel={() => setShowAddModal(false)} submitting={submitting} />
      </Modal>

      <Modal isOpen={Boolean(editingLead)} onClose={() => setEditingLead(null)} title={`Edit Lead #${editingLead?.lead_number}`}>
        {editingLead && (
          <LeadForm
            initialData={editingLead}
            onSubmit={handleUpdate}
            onCancel={() => setEditingLead(null)}
            submitting={submitting}
            submitLabel="Update & Re-score"
          />
        )}
      </Modal>

      <Modal isOpen={Boolean(deletingLead)} onClose={() => setDeletingLead(null)} title="Confirm Lead Deletion">
        <div className="space-y-4">
          <p className="text-sm text-slate-700">
            Are you sure you want to permanently delete Lead <strong>#{deletingLead?.lead_number}</strong> (
            {deletingLead?.full_name || 'Prospective Student'})? This action cannot be undone.
          </p>
          <div className="flex justify-end gap-3">
            <button
              type="button"
              onClick={() => setDeletingLead(null)}
              className="px-4 py-2 rounded-xl text-sm border border-slate-200 text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="button"
              disabled={submitting}
              onClick={handleDelete}
              className="px-4 py-2 rounded-xl text-sm font-semibold bg-rose-600 text-white hover:bg-rose-700 disabled:opacity-60"
            >
              {submitting ? 'Deleting...' : 'Delete Lead'}
            </button>
          </div>
        </div>
      </Modal>
    </DashboardLayout>
  );
}
