import type { ComponentProps } from 'react';
import { useTranslation } from 'react-i18next';
import { useRequestFailure, type RequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { QueryErrorState } from '../feedback/QueryState';
import { ServerCodes } from './ServerCodes';

/** A lead says that something was not done, so it stays away when that is not known. */
const linesUnder = (failure: RequestFailure, lead?: string) => [...(lead && !failure.unknownOutcome ? [lead] : []), ...failure.lines];

/** A failed team request: what happened and what to do, with the server's codes and words in a disclosure. */
export const RequestFailureText = ({ failure, lead, subject }: { failure: RequestFailure; lead?: string; subject?: string }) => (
    <>
        {linesUnder(failure, lead).map((line, index) => <p key={index} className="wrap-anywhere">{line}</p>)}
        <ServerCodes codes={failure.codes} messages={failure.messages} subject={subject} />
    </>
);

type RequestErrorStateProps = Omit<ComponentProps<typeof QueryErrorState>, 'error' | 'message' | 'children' | 'fallback'> & {
    error: unknown;
    /** What could not be done, said before what went wrong. */
    lead?: string;
    /** The failed request changes something, so a lost answer leaves the outcome unknown. */
    write?: boolean;
};

/** The shared error box for a failed team request. */
export const RequestErrorState = ({ error, lead, write, title, ...props }: RequestErrorStateProps) => {
    const { t } = useTranslation();
    const describe = useRequestFailure();
    const failure = describe(error, write);
    const [first, ...rest] = linesUnder(failure, lead);
    return (
        // The box is titled for a read that failed; after a change its title says nothing about how that ended.
        <QueryErrorState {...props} title={title ?? (write ? t('agentTeamSetup.errorTitle') : undefined)} message={first}>
            <RequestFailureText failure={{ ...failure, lines: rest }} />
        </QueryErrorState>
    );
};
