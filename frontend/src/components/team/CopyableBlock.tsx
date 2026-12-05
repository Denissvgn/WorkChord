import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Copy } from 'lucide-react';
import { copyText } from '../../utils/copyText';
import { Button } from '../common/Button';

const P = 'agentTeamSetup.connect.copy';

/**
 * A displayed block of non-secret text with a Copy button. The button copies the `text` it is given, the same
 * string the block renders, and a status line names the artifact and the actor it was copied for. The text keeps
 * its line breaks and scrolls sideways inside its own box, so a long line never widens the page.
 */
export const CopyableBlock = ({ text, label, actor, className = '' }: {
    text: string;
    /** What the block is, for the accessible names and the status line. */
    label: string;
    /** The team member the artifact belongs to. */
    actor: string;
    className?: string;
}) => {
    const { t } = useTranslation();
    // The result belongs to the text, artifact and actor it was made for; once any changes it no longer shows.
    const key = `${actor}\n${label}\n${text}`;
    const [result, setResult] = useState<{ key: string; outcome: 'copied' | 'failed' } | null>(null);
    const outcome = result?.key === key ? result.outcome : null;
    const live = useRef(true);
    useEffect(() => { live.current = true; return () => { live.current = false; }; }, []);
    const copy = async () => {
        // Clear first so a repeated result is a change the screen reader announces again.
        setResult(null);
        const ok = await copyText(text);
        if (live.current) setResult({ key, outcome: ok ? 'copied' : 'failed' });
    };
    return <div data-copyable-block className={`min-w-0 max-w-full space-y-1 ${className}`}>
        <div className="flex flex-wrap items-center gap-2">
            <Button variant="secondary" size="sm" className="min-h-11 min-w-11" aria-label={t(`${P}.buttonFor`, { artifact: label, actor })} onClick={() => { void copy(); }}>
                <Copy aria-hidden="true" className="h-4 w-4" /> {t(`${P}.button`)}
            </Button>
            <p role="status" data-copy-status={outcome ?? undefined} className={`min-w-0 break-words text-xs ${outcome === 'failed' ? 'font-medium' : 'text-content-secondary'}`}>
                {outcome ? t(`${P}.${outcome}`, { artifact: label, actor }) : ''}
            </p>
        </div>
        {/* eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- The scrollable text must be keyboard-accessible. */}
        <pre tabIndex={0} role="region" aria-label={label} className="max-w-full overflow-x-auto rounded-md border border-border bg-surface-muted p-3 text-xs"><code>{text}</code></pre>
    </div>;
};
