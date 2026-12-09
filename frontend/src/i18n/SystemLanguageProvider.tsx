import { type ReactNode, useEffect } from 'react';
import { useTranslation } from 'react-i18next';

interface SystemLanguageProviderProps {
    children: ReactNode;
}

// The workspace language reaches every session, admin included, through the identity response, which
// IdentityProvider applies. This provider only keeps the document language in step with the interface; it does
// not switch the language itself, so a cached settings value can never undo the identity's value.
export const SystemLanguageProvider = ({ children }: SystemLanguageProviderProps) => {
    const { i18n } = useTranslation();

    useEffect(() => {
        const language = (i18n.resolvedLanguage || i18n.language || 'en').split('-')[0];
        document.documentElement.lang = language === 'ru' ? 'ru' : 'en';
    }, [i18n.language, i18n.resolvedLanguage]);

    return <>{children}</>;
};
