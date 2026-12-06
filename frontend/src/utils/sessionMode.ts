/**
 * Whether this tab runs on an agent's read-only admin session. Set by the identity provider from
 * `/auth/me`; read where no React context reaches, such as the wording of a refused request.
 */
let agentAdminSession = false;

export const setAgentAdminSessionMode = (value: boolean) => {
    agentAdminSession = value;
};

export const isAgentAdminSessionMode = () => agentAdminSession;
