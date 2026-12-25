import { useTranslation } from 'react-i18next';

/**
 * The codes a server sent, kept out of the guidance that already explains them and still there to quote.
 * `subject` names what they belong to, so that two disclosures on one page can be told apart.
 */
export const ServerCodes = ({ codes, subject }: { codes: readonly string[]; subject?: string }) => {
    const { t } = useTranslation();
    if (codes.length === 0) return null;
    const title = t(codes.length > 1 ? 'agentTeamSetup.serverCodes' : 'agentTeamSetup.connect.serverCode');
    return (
        <details className="text-sm font-normal">
            <summary className="cursor-pointer py-1 text-content-secondary max-sm:min-h-11" aria-label={subject ? `${title}: ${subject}` : undefined}>{title}</summary>
            <ul className="m-0 list-none space-y-1 p-0">
                {codes.map(code => <li key={code}><code className="mono break-all">{code}</code></li>)}
            </ul>
        </details>
    );
};
