import { render, screen } from '@testing-library/react';
import LeadScoreBadge from '../components/leads/LeadScoreBadge';

describe('LeadScoreBadge', () => {
  it('renders High Potential badge for scores 80-100', () => {
    render(<LeadScoreBadge score={92} category="High Potential" />);
    expect(screen.getByText(/92\/100/)).toBeInTheDocument();
    expect(screen.getByText(/High Potential/)).toBeInTheDocument();
  });

  it('renders Unscored when score is null', () => {
    render(<LeadScoreBadge score={null} category={null} />);
    expect(screen.getByText('Unscored')).toBeInTheDocument();
  });
});
