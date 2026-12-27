import { useState } from 'react';
import { useMutation, useQuery, useQueryClient, type QueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Upload } from 'lucide-react';
import { useIdentity } from '../../features/identity/identityContext';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import { agentService } from '../../services/agentService';
import type { ModelCard, ModelCardImportItem, ModelCardImportReport } from '../../types/agent';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { createAgentCommandMetadata } from '../../utils/modelRouting';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { Textarea } from '../common/Textarea';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { ModelCardsView } from './ModelCardsView';
import { useAgentReasonRefusal } from '../../hooks/useAgentReasonRefusal';

const cardKey = (item: ModelCardImportItem) => typeof item.key === 'string' ? item.key.trim().toLowerCase() : '';

const readCards = (source: string): ModelCardImportItem[] | null => {
    try {
        const input = JSON.parse(source);
        const items: unknown = Array.isArray(input) ? input
            : typeof input?.key === 'string' && !('cards' in input) ? [input] : input?.cards;
        if (Array.isArray(items) && items.length >= 1 && items.length <= 100
            && items.every(item => item && typeof item === 'object' && !Array.isArray(item))) return items;
    } catch {
        // The form provides the same guidance for malformed JSON and an unsupported batch shape.
    }
    return null;
};

const refreshCards = async (client: QueryClient) => {
    await Promise.all([
        client.invalidateQueries({ queryKey: ['agent-model-cards'] }),
        client.invalidateQueries({ queryKey: ['agent-model-catalog'] }),
        client.invalidateQueries({ queryKey: ['agent-model-bindings'] }),
        client.invalidateQueries({ queryKey: ['tasks', 'model-choice'] }),
    ]);
};

interface Preview {
    report: ModelCardImportReport;
    accepted: { item: ModelCardImportItem; sourceIndex: number }[];
}

const ImportResults = ({ report, title, sourceIndex }: { report: ModelCardImportReport; title: string; sourceIndex?: (index: number) => number }) => {
    const { t } = useTranslation();
    return <section className="space-y-2 rounded-md border border-border p-3 text-sm" aria-label={title}>
        <h4 className="font-semibold">{title}</h4>
        <ul className="space-y-1">
            {(['created', 'updated', 'unchanged'] as const).flatMap(outcome => report[outcome].map(key => (
                <li key={key}>{t(`modelCardManagement.result.${report.dry_run ? 'preview' : 'applied'}.${outcome}`, { key })}</li>
            )))}
            {report.refused.map(item => (
                <li key={item.index} className="text-feedback-danger-foreground">
                    {t('modelCardManagement.refused', { item: (sourceIndex?.(item.index) ?? item.index) + 1, key: item.key || t('modelCardManagement.untitled'), message: item.message })}
                    {item.errors.length > 0 && <ul className="list-disc pl-5">
                        {item.errors.map((error, index) => <li key={index}>{error.field} · {error.message}</li>)}
                    </ul>}
                </li>
            ))}
        </ul>
    </section>;
};

const ModelCardImport = ({ onClose }: { onClose: () => void }) => {
    const { t } = useTranslation();
    const client = useQueryClient();
    const [source, setSource] = useState('');
    const [reason, setReason] = useState('');
    const reasonRefusal = useAgentReasonRefusal(reason);
    const [inputError, setInputError] = useState<string | null>(null);
    const [reading, setReading] = useState(false);
    const [preview, setPreview] = useState<Preview | null>(null);

    // feedback-policy: mutation pending,inline - the preview reports every item and never writes.
    const previewMutation = useMutation({
        mutationFn: async (items: ModelCardImportItem[]) => {
            const current = await agentService.getModelCards();
            const revisions = new Map(current.map(card => [card.key, card.revision]));
            const guarded = items.map(item => {
                if (item.create_only !== undefined && typeof item.create_only !== 'boolean') return item;
                if (item.create_only || item.expected_revision != null) return item;
                const revision = revisions.get(cardKey(item));
                return revision === undefined ? { ...item, create_only: true } : { ...item, expected_revision: revision };
            });
            const report = await agentService.importModelCards(
                { cards: guarded, dry_run: true }, createAgentCommandMetadata('Preview model card import'),
            );
            const changes = new Set([...report.created, ...report.updated]);
            const refused = new Set(report.refused.map(item => item.index));
            const accepted = guarded.flatMap((item, sourceIndex) =>
                changes.has(cardKey(item)) && !refused.has(sourceIndex) ? [{ item, sourceIndex }] : []);
            return { report, accepted };
        },
        onSuccess: setPreview,
    });

    // feedback-policy: mutation pending,inline - report actual item outcomes and require a new preview to retry.
    const apply = useMutation({
        mutationFn: async (reviewed: Preview) => {
            const report = await agentService.importModelCards(
                { cards: reviewed.accepted.map(({ item }) => item), dry_run: false }, createAgentCommandMetadata(reason),
            );
            return { report, reviewed };
        },
        onSettled: async () => { await refreshCards(client); },
    });
    const busy = reading || previewMutation.isPending || apply.isPending;
    const updateSource = (value: string) => {
        setSource(value);
        setPreview(null);
        setInputError(null);
        setReason('');
        previewMutation.reset();
        apply.reset();
    };

    return <Modal open onClose={onClose} closeDisabled={busy} closeLabel={t('actions.close')}
        title={t('modelCardManagement.import')} contentClassName="space-y-3">
        <form className="space-y-3" onSubmit={event => {
            event.preventDefault();
            if (busy) return;
            previewMutation.reset();
            apply.reset();
            setPreview(null);
            const items = readCards(source);
            setInputError(items ? null : t('modelCardManagement.invalidBatch'));
            if (items) previewMutation.mutate(items);
        }}>
            <Input type="file" accept=".json,application/json" label={t('modelCardManagement.file')} disabled={busy} onChange={async event => {
                const file = event.target.files?.[0];
                event.target.value = '';
                if (!file) return;
                setReading(true);
                try { updateSource(await file.text()); }
                catch { updateSource(''); setInputError(t('modelCardManagement.fileError')); }
                finally { setReading(false); }
            }} />
            <Textarea label={t('modelCardManagement.json')} help={t('modelCardManagement.jsonHelp')} error={inputError ?? undefined}
                value={source} disabled={busy} onChange={event => updateSource(event.target.value)} />
            <Button type="submit" variant="secondary" disabled={busy || !source.trim()} isLoading={previewMutation.isPending}>
                {t('modelCardManagement.preview')}
            </Button>
        </form>
        {previewMutation.isError && <p role="alert">{getApiErrorMessage(previewMutation.error, t('modelCardManagement.previewFailed'))}</p>}
        {preview && <ImportResults report={preview.report} title={t('modelCardManagement.previewResults')} />}
        {preview && preview.accepted.length > 0 && !apply.isSuccess && !apply.isError && (
            <form className="space-y-2" onSubmit={event => {
                event.preventDefault();
                if (reason.trim() && !reasonRefusal && !busy) apply.mutate(preview);
            }}>
                <Input label={t('modelCardManagement.reason')} value={reason} onChange={event => setReason(event.target.value)} disabled={busy} required error={reasonRefusal} />
                <Button type="submit" disabled={busy || !reason.trim() || Boolean(reasonRefusal)} isLoading={apply.isPending}>
                    {t('modelCardManagement.apply', { count: preview.accepted.length })}
                </Button>
            </form>
        )}
        {apply.isSuccess && <div role="status" className="space-y-2">
            <ImportResults report={apply.data.report} title={t('modelCardManagement.appliedResults')}
                sourceIndex={index => apply.data.reviewed.accepted[index]?.sourceIndex ?? index} />
            {apply.data.report.refused.length > 0 && <p>{t('modelCardManagement.reviewAgain')}</p>}
        </div>}
        {apply.isError && <p role="alert">
            {getApiErrorMessage(apply.error, t('modelCardManagement.applyFailed'))}{' '}{t('modelCardManagement.reviewAgain')}
        </p>}
    </Modal>;
};

export const ModelCardManagement = ({ cardKey }: { cardKey?: string | null }) => {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { hasAgentKey } = useAgentAccess();
    const agentReadOnly = useAgentAdminSession() !== null;
    const identity = useIdentity()?.identity;
    // The transport suppresses a stored agent key when a person is signed in.
    const usingKey = hasAgentKey && identity?.principal?.kind !== 'human' && !agentReadOnly;
    const { readOnly } = useReadOnly();
    const client = useQueryClient();
    const [importOpen, setImportOpen] = useState(false);
    const [target, setTarget] = useState<ModelCard | null>(null);
    const [reason, setReason] = useState('');
    const reasonRefusal = useAgentReasonRefusal(reason);
    const [retired, setRetired] = useState<string | null>(null);

    // feedback-policy: query loading,error,retry,empty - an empty scope set allows browsing and hides writes.
    const capabilities = useQuery({
        queryKey: ['agent-capabilities'], queryFn: agentService.getCapabilities,
        enabled: usingKey, retry: protectedQueryRetry,
    });
    const scopes = capabilities.isSuccess ? capabilities.data.scopes : [];
    const canWrite = !readOnly && (!usingKey
        ? hasAdminAccess : scopes.includes('admin') || scopes.includes('catalog:write'));
    const showBindings = !usingKey || scopes.includes('admin') || scopes.includes('planning:read');

    // feedback-policy: mutation pending,inline - confirm a specific card revision and refresh on an intervening change.
    const retire = useMutation({
        mutationFn: (card: ModelCard) => agentService.retireModelCard(
            card.key, { expected_revision: card.revision }, createAgentCommandMetadata(reason),
        ),
        onSuccess: async (_receipt, card) => {
            setTarget(null);
            setRetired(card.name);
            await refreshCards(client);
        },
        onError: async error => {
            if (getApiErrorStatus(error) === 409) await refreshCards(client);
        },
    });

    return <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm text-content-secondary">{t('modelCards.description')}</p>
            {canWrite && <Button type="button" aria-haspopup="dialog" onClick={() => { setRetired(null); setImportOpen(true); }}>
                <Upload className="h-4 w-4" aria-hidden="true" />
                {t('modelCardManagement.import')}
            </Button>}
        </div>
        {usingKey && capabilities.isPending && <QueryLoadingState message={t('modelCards.loading')} />}
        {usingKey && capabilities.isError && <QueryErrorState error={capabilities.error} fallback={t('modelCards.loadFailed')}
            onRetry={() => void capabilities.refetch()} isRetrying={capabilities.isFetching} />}
        {!canWrite && (hasAdminAccess || (usingKey && capabilities.isSuccess) || agentReadOnly) && <p className="text-sm text-content-secondary">
            {t(readOnly ? 'disabledReasons.readOnlySession' : 'modelCardManagement.writeAccess')}
        </p>}
        {canWrite && importOpen && <ModelCardImport onClose={() => setImportOpen(false)} />}
        {retired && <p role="status">{t('modelCardManagement.retiredSuccess', { name: retired })}</p>}
        <ModelCardsView cardKey={cardKey} showBindings={showBindings} defaultState="active" onRetire={canWrite ? card => {
            setRetired(null);
            retire.reset();
            setReason('');
            setTarget(card);
        } : undefined} />
        <Modal open={canWrite && target !== null} title={t('modelCardManagement.retireCard', { name: target?.name })} closeLabel={t('actions.close')}
            onClose={() => setTarget(null)} closeDisabled={retire.isPending}>
            <form className="space-y-3" onSubmit={event => {
                event.preventDefault();
                if (target && canWrite && reason.trim() && !reasonRefusal && !retire.isPending && !retire.isError) retire.mutate(target);
            }}>
                <p>{t('modelCardManagement.retireWarning')}</p>
                <Input label={t('modelCardManagement.reason')} value={reason} onChange={event => setReason(event.target.value)} disabled={retire.isPending} required error={reasonRefusal} />
                {retire.isError && <p role="alert">{getApiErrorMessage(retire.error, t('modelCardManagement.retireFailed'))}{' '}
                    {t('modelCardManagement.reviewRetirementAgain')}</p>}
                <div className="flex flex-wrap justify-end gap-2">
                    <Button type="button" variant="secondary" onClick={() => setTarget(null)} disabled={retire.isPending}>{t('actions.cancel')}</Button>
                    <Button type="submit" variant="danger" disabled={!canWrite || !reason.trim() || Boolean(reasonRefusal) || retire.isError} isLoading={retire.isPending}>
                        {t('modelCardManagement.retire')}
                    </Button>
                </div>
            </form>
        </Modal>
    </div>;
};
