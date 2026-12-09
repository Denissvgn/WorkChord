import { useId, useState } from 'react';
import {
    ArrowDownUp,
    ChevronRight,
    CircleHelp,
    Command,
    CornerDownLeft,
    Keyboard,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Link, useLocation } from 'react-router-dom';
import { useSingleKeyShortcutPreference } from '../../hooks/useSingleKeyShortcutPreference';
import {
    getHelpContext,
    type WorkflowGuideKey,
} from '../../navigation/helpContexts';
import { Checkbox } from '../common/Checkbox';
import {
    PlanningWorkflowHelpContent,
} from '../planning/PlanningWorkflowHelpContent';
import { SettingsGoalHelpContent } from '../settings/SettingsGoalHelpContent';
import { TaskWorkflowHelpContent } from '../tasks/TaskWorkflowHelpContent';
import { SlideOverDrawer } from '../ui';
import { openCommandMenu } from './commandMenuEvents';
import { openSetupGuide } from './setupGuideEvents';
import { useScopeLink } from '../../features/scope/useScopeLink';

import { Button } from '../../components/common/Button';
const TASK_SHORTCUTS = [
    { key: 'N', labelKey: 'commandMenu.commands.newTask.label' },
    { key: 'F', labelKey: 'commandMenu.commands.filters.label' },
    { key: 'R', labelKey: 'commandMenu.commands.reorder.label' },
    { key: 'B', labelKey: 'commandMenu.commands.bulkEdit.label' },
    { key: 'M', labelKey: 'commandMenu.commands.merge.label' },
] as const;

export const ContextHelp = () => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    const location = useLocation();
    const shortcutDescriptionId = useId();
    const [open, setOpen] = useState(false);
    const {
        enabled: singleKeyShortcutsEnabled,
        setEnabled: setSingleKeyShortcutsEnabled,
    } = useSingleKeyShortcutPreference();
    const helpContext = getHelpContext(location.pathname);
    // Single-key task actions are wired on the Tasks list only, not on the agent pipeline view.
    const showTaskShortcuts = helpContext.routeKey === 'tasks';
    const pageTitle = t(helpContext.pageTitleKey);
    const destinationTitle = t(helpContext.destination.labelKey, helpContext.destination.defaultLabel);
    const setupGuide = helpContext.setupGuide;

    const closeForNavigation = () => {
        setOpen(false);
        if (typeof window === 'undefined') return;
        window.setTimeout(() => {
            document.getElementById('workspace-main')?.focus();
        }, 0);
    };

    const openCommands = () => {
        setOpen(false);
        if (typeof window === 'undefined') return;
        window.setTimeout(openCommandMenu, 0);
    };

    const openSetup = () => {
        setOpen(false);
        openSetupGuide();
    };

    const workflowContent = (workflow: WorkflowGuideKey | undefined) => {
        if (workflow === 'plan') {
            return <PlanningWorkflowHelpContent surface="plan" showAction={false} />;
        }
        if (workflow === 'gantt') {
            return <PlanningWorkflowHelpContent surface="gantt" showAction={false} />;
        }
        if (workflow === 'tasks') {
            return <TaskWorkflowHelpContent showAction={false} />;
        }
        if (workflow === 'settings') {
            return <SettingsGoalHelpContent onNavigate={closeForNavigation} />;
        }
        return null;
    };

    return (
        <>
            <Button
                type="button"
                className="context-help-trigger"
                aria-label={t('contextHelp.openForPage', { page: pageTitle })}
                title={t('contextHelp.trigger')}
                aria-expanded={open}
                aria-haspopup="dialog"
                onClick={() => setOpen(true)}
             variant="secondary">
                <CircleHelp aria-hidden="true" className="h-4 w-4" />
                <span className="context-help-trigger-label">{t('contextHelp.trigger')}</span>
            </Button>
            <SlideOverDrawer
                open={open}
                title={t('contextHelp.title')}
                subtitle={t('contextHelp.subtitle', { page: pageTitle })}
                icon={<CircleHelp aria-hidden="true" className="h-4 w-4" />}
                onClose={() => setOpen(false)}
                className="context-help-drawer"
            >
                <div className="context-help-content">
                    <section
                        className="context-help-section context-help-current"
                        aria-labelledby="context-help-current-heading"
                    >
                        <header>
                            <span>{t('contextHelp.currentWorkflow', { page: pageTitle })}</span>
                            <h4 id="context-help-current-heading">{destinationTitle}</h4>
                            <p>{t(helpContext.summaryKey)}</p>
                        </header>
                        {helpContext.workflow && (
                            <div className="context-help-provider">
                                {workflowContent(helpContext.workflow)}
                            </div>
                        )}
                    </section>

                    <section className="context-help-section" aria-labelledby="context-help-glossary-heading">
                        <header>
                            <h4 id="context-help-glossary-heading">{t('contextHelp.glossaryTitle')}</h4>
                        </header>
                        <dl className="space-y-2 text-sm">
                            {helpContext.glossary.map(term => (
                                <div key={term}>
                                    <dt className="font-semibold text-content-primary">{t(`contextHelp.glossary.${term}.term`)}</dt>
                                    <dd className="text-content-secondary">{t(`contextHelp.glossary.${term}.definition`)}</dd>
                                </div>
                            ))}
                        </dl>
                    </section>

                    <section
                        className="context-help-section"
                        aria-labelledby="context-help-setup-heading"
                    >
                        <header>
                            <h4 id="context-help-setup-heading">{t(setupGuide.labelKey, setupGuide.defaultLabel)}</h4>
                            <p>{t(setupGuide.descriptionKey)}</p>
                        </header>
                        <div className="context-help-global-shortcuts">
                            <Button type="button" onClick={openSetup} variant="secondary">
                                <span className="context-help-shortcut-icon" aria-hidden="true">
                                    <CircleHelp className="h-4 w-4" />
                                </span>
                                <span>
                                    <strong>{t(setupGuide.actionKey)}</strong>
                                </span>
                                <ChevronRight aria-hidden="true" className="h-4 w-4" />
                            </Button>
                        </div>
                    </section>

                    <section
                        className="context-help-section"
                        aria-labelledby="context-help-shortcuts-heading"
                    >
                        <header>
                            <span>{t('contextHelp.expertPath')}</span>
                            <h4 id="context-help-shortcuts-heading">{t('contextHelp.shortcuts.title')}</h4>
                            <p>{t(showTaskShortcuts
                                ? 'contextHelp.shortcuts.description'
                                : 'contextHelp.shortcuts.globalDescription')}</p>
                        </header>

                        <div className="context-help-global-shortcuts">
                            <Button type="button" onClick={openCommands} variant="secondary">
                                <span className="context-help-shortcut-icon" aria-hidden="true">
                                    <Command className="h-4 w-4" />
                                </span>
                                <span>
                                    <strong>{t('commandMenu.triggerLabel')}</strong>
                                    <span>{t('contextHelp.shortcuts.commandsBody')}</span>
                                </span>
                                <kbd>{t('commandMenu.openShortcut')}</kbd>
                            </Button>
                            <div>
                                <span className="context-help-shortcut-icon" aria-hidden="true">
                                    <ArrowDownUp className="h-4 w-4" />
                                </span>
                                <span>
                                    <strong>{t('contextHelp.shortcuts.reviewCommands')}</strong>
                                    <span>{t('contextHelp.shortcuts.reviewCommandsBody')}</span>
                                </span>
                                <span className="context-help-key-pair" aria-hidden="true">
                                    <kbd>↑↓</kbd>
                                    <kbd><CornerDownLeft className="h-3 w-3" /></kbd>
                                </span>
                            </div>
                        </div>

                        {showTaskShortcuts && (
                            <div className="context-help-task-shortcuts">
                                <div className="context-help-task-shortcuts-head">
                                    <span>
                                        <Keyboard aria-hidden="true" className="h-4 w-4" />
                                        <strong>{t('contextHelp.shortcuts.taskKeys')}</strong>
                                    </span>
                                    <span
                                        className="context-help-shortcut-status"
                                        data-enabled={singleKeyShortcutsEnabled || undefined}
                                    >
                                        {t(singleKeyShortcutsEnabled
                                            ? 'contextHelp.shortcuts.enabled'
                                            : 'contextHelp.shortcuts.disabled')}
                                    </span>
                                </div>
                                <ul aria-label={t('contextHelp.shortcuts.taskKeys')}>
                                    {TASK_SHORTCUTS.map(shortcut => (
                                        <li key={shortcut.key}>
                                            <kbd>{shortcut.key}</kbd>
                                            <span>{t(shortcut.labelKey)}</span>
                                        </li>
                                    ))}
                                </ul>
                                <Checkbox
                                    checked={singleKeyShortcutsEnabled}
                                    onChange={setSingleKeyShortcutsEnabled}
                                    label={t('commandMenu.singleKeyShortcuts.label')}
                                    aria-describedby={shortcutDescriptionId}
                                />
                                <p id={shortcutDescriptionId}>
                                    {t('commandMenu.singleKeyShortcuts.description')}
                                </p>
                            </div>
                        )}
                    </section>

                    <section
                        className="context-help-section"
                        aria-labelledby="context-help-related-heading"
                    >
                        <header>
                            <h4 id="context-help-related-heading">{t('contextHelp.related.title')}</h4>
                            <p>{t('contextHelp.related.description')}</p>
                        </header>
                        <nav
                            className="context-help-related-links"
                            aria-label={t('contextHelp.related.navigationLabel')}
                        >
                            {helpContext.relatedLinks.map(link => (
                                <Link
                                    key={link.to}
                                    to={scopeLink(link.to)}
                                    onClick={closeForNavigation}
                                >
                                    <span>
                                        <strong>
                                            {t('contextHelp.related.openDestination', {
                                                destination: t(link.labelKey, link.defaultLabel),
                                            })}
                                        </strong>
                                    </span>
                                    <ChevronRight aria-hidden="true" className="h-4 w-4" />
                                </Link>
                            ))}
                        </nav>
                    </section>
                </div>
            </SlideOverDrawer>
        </>
    );
};
