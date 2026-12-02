import { QueryClient, QueryObserver } from '@tanstack/react-query';
import { expect, it, vi } from 'vitest';
import { installWorkFreshness } from './workQueryFreshness';

const roots = ['human-my-work', 'human-review-queue', 'personal-inbox',
    'personal-deliveries', 'time-entries', 'time-report', 'plan-assignment', 'plan-schedule-workloads'];

const cases = roots.flatMap(root => ['polling', 'mutation'].map(behavior => ({ root, behavior })));

it.each(cases)('applies $behavior freshness to $root', async ({ root, behavior }) => {
    const client = new QueryClient();
    const stop = installWorkFreshness(client);
    try {
        client.setQueryData([root], { loaded: true });
        if (behavior === 'polling') {
            const observer = new QueryObserver(client, {
                queryKey: [root], queryFn: async () => ({ loaded: true }), enabled: true });
            const unsubscribe = observer.subscribe(() => {});
            try {
                const query = client.getQueryCache().find({ queryKey: [root] })!;
                expect(query.isActive()).toBe(true);
                const interval = client.defaultQueryOptions({ queryKey: query.queryKey }).refetchInterval;
                expect(interval).toBeTypeOf('function');
                if (typeof interval === 'function') expect(interval(query)).toBe(30000);
            } finally {
                unsubscribe();
            }
        } else {
            await client.getMutationCache().build(client, { mutationFn: async () => ({ saved: true }) }).execute(undefined);
            expect(client.getQueryState([root])?.isInvalidated).toBe(true);
        }
    } finally {
        stop();
        client.clear();
    }
});

it.each(['plan-assignment', 'plan-schedule-workloads'])('refetches active %s after a task mutation', async root => {
    const client = new QueryClient();
    const stop = installWorkFreshness(client);
    let hours = 40;
    const observer = new QueryObserver(client, { queryKey: [root, 1], queryFn: async () => hours });
    const unsubscribe = observer.subscribe(() => {});
    try {
        await observer.refetch();
        hours = 0;
        await client.getMutationCache().build(client, { mutationKey: ['tasks'], mutationFn: async () => ({}) }).execute(undefined);
        await vi.waitFor(() => expect(client.getQueryData([root, 1])).toBe(0));
        hours = 40;
        await client.getMutationCache().build(client, { mutationKey: ['tasks'], mutationFn: async () => ({}) }).execute(undefined);
        await vi.waitFor(() => expect(client.getQueryData([root, 1])).toBe(40));
    } finally { unsubscribe(); stop(); client.clear(); }
});
