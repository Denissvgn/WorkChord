import { useTranslation } from 'react-i18next';
import { AGENT_REASON_MAX_LENGTH, agentReasonProblem } from '../utils/agentReason';

/**
 * The sentence that refuses a typed reason before it is sent, for a field whose text goes into the request header
 * alone; undefined when the text can be sent.
 */
export const useAgentReasonRefusal = (text: string): string | undefined => {
    const { t } = useTranslation();
    const problem = agentReasonProblem(text);
    return problem ? t(`agentTeamSetup.reasonRefused.${problem}`, { limit: AGENT_REASON_MAX_LENGTH }) : undefined;
};
