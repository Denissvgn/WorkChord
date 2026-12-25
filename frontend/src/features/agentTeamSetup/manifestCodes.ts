import { useCallback } from 'react';
import { useTranslation } from 'react-i18next';

export interface ManifestCodeText {
    label: string;
    recovery: string;
    /** False when the page has no text for the code, so the generic line is shown. */
    known: boolean;
}

/**
 * Plain-language text for a code the team-setup validation, plan, apply or status can return:
 * what it means and how to recover. A code without text gets a generic line; the caller keeps
 * the raw code in a disclosure either way.
 */
export function useManifestCodeText(): (code: string) => ManifestCodeText {
    const { t, i18n } = useTranslation();
    return useCallback((code: string) => {
        const key = `agentTeamSetup.codes.${code}`;
        if (/^[a-z][a-z0-9_]*$/.test(code) && i18n.exists(`${key}.label`)) {
            return { label: t(`${key}.label`), recovery: t(`${key}.recovery`), known: true };
        }
        return {
            label: t('agentTeamSetup.unknownCode.label'),
            recovery: t('agentTeamSetup.unknownCode.recovery'),
            known: false,
        };
    }, [t, i18n]);
}
