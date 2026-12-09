import type { ReactNode } from 'react';
import { Button } from '../../components/common/Button';
import { ButtonLink } from '../../components/common/ButtonLink';
import { InlineEmptyState } from '../../components/ui/InlineEmptyState';
import { DisabledControl } from '../../components/common/DisabledControl';
import { useNextSetupAction, type NextAction } from './useNextSetupAction';

/**
 * An empty page or view: what appears here, and the one button that fills it. The button is the
 * next first-run step, or the page's own fallback once setup has no step left. `disabledReason` (such as
 * a read-only session's) turns off a button that would create something and says why; a link stays a link.
 */
export const NextStepEmptyState = ({ title, description, icon, className, fallback, onCreateProject, headingLevel = 2, disabledReason }: {
    title?: ReactNode;
    description: ReactNode;
    icon?: ReactNode;
    className?: string;
    fallback: NextAction;
    onCreateProject?: () => void;
    headingLevel?: 2 | 3;
    disabledReason?: string | null;
}) => {
    const action = useNextSetupAction({ fallback, onCreateProject });
    return (
        <InlineEmptyState
            icon={icon}
            title={title}
            description={description}
            className={className}
            headingLevel={headingLevel}
            actions={'to' in action ? (
                <ButtonLink variant="primary" to={action.to}>{action.label}</ButtonLink>
            ) : (
                <DisabledControl reason={disabledReason}>
                    {props => <Button {...props} variant="primary" onClick={action.onClick}>{action.label}</Button>}
                </DisabledControl>
            )}
        />
    );
};
