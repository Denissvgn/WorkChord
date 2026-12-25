import type { ComponentProps } from 'react';
import { useRequestFailure, type RequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { QueryErrorState } from '../feedback/QueryState';
import { ServerCodes } from './ServerCodes';

/** A failed team request: what happened and what to do, with the server's codes and words in a disclosure. */
export const RequestFailureText = ({ failure, lead, subject }: { failure: RequestFailure; lead?: string; subject?: string }) => (
    <>
        {[...(lead ? [lead] : []), ...failure.lines].map((line, index) => <p key={index} className="wrap-anywhere">{line}</p>)}
        <ServerCodes codes={failure.codes} messages={failure.messages} subject={subject} />
    </>
);

type RequestErrorStateProps = Omit<ComponentProps<typeof QueryErrorState>, 'error' | 'message' | 'children' | 'fallback'> & {
    error: unknown;
    /** What the page was doing, said before what went wrong. */
    lead?: string;
    /** The failed request changes something, so a lost answer leaves the outcome unknown. */
    write?: boolean;
};

/** The shared error box for a failed team request. */
export const RequestErrorState = ({ error, lead, write, ...props }: RequestErrorStateProps) => {
    const describe = useRequestFailure();
    const failure = describe(error, write);
    const [first, ...rest] = [...(lead ? [lead] : []), ...failure.lines];
    return (
        <QueryErrorState {...props} message={first}>
            <RequestFailureText failure={{ ...failure, lines: rest }} />
        </QueryErrorState>
    );
};
