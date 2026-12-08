export const isValidEmail = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(email || '').trim());

export const validateLeadForm = (data) => {
  const errors = {};
  if (!data.lead_origin?.trim()) errors.lead_origin = 'Lead origin is required.';
  if (!data.lead_source?.trim()) errors.lead_source = 'Lead source is required.';
  if (Number(data.total_visits) < 0) errors.total_visits = 'Total visits cannot be negative.';
  if (Number(data.total_time_spent_on_website) < 0) {
    errors.total_time_spent_on_website = 'Time spent cannot be negative.';
  }
  if (Number(data.page_views_per_visit) < 0) {
    errors.page_views_per_visit = 'Page views cannot be negative.';
  }
  if (data.email && !isValidEmail(data.email)) {
    errors.email = 'Please enter a valid email address.';
  }
  return errors;
};
