import { screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { renderWithProviders } from '../../test/renderWithProviders';
import { ModelQuotaLinks } from './ModelQuotaLinks';

vi.mock('../../services/supplierQuotaService', () => ({ supplierQuotaService: { resolveModel: vi.fn() } }));

it('links every account the server resolves for a shared model', async () => {
    vi.mocked(supplierQuotaService.resolveModel).mockResolvedValue({ status: 'ambiguous', reason: null,
        candidates: [{ account_id: 7, account_key: 'engineering' }, { account_id: 2, account_key: 'operations' }] });
    renderWithProviders(<ModelQuotaLinks catalogKey="deep-reasoning" />);
    expect(await screen.findByRole('link', { name: 'engineering' })).toHaveAttribute('href', '/team?tab=quotas&accountId=7');
    expect(screen.getByRole('link', { name: 'operations' })).toHaveAttribute('href', '/team?tab=quotas&accountId=2');
    expect(supplierQuotaService.resolveModel).toHaveBeenCalledWith('deep-reasoning');
});

it('explains a local model without offering an account to edit', async () => {
    vi.mocked(supplierQuotaService.resolveModel).mockResolvedValue({ status: 'none', reason: 'local_model', candidates: [] });
    renderWithProviders(<ModelQuotaLinks catalogKey="fast-local" />);
    expect(await screen.findByText('This model runs locally.')).toBeVisible();
    expect(screen.queryByRole('link')).toBeNull();
});
