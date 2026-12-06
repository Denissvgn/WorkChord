/**
 * Copy for the admin view: the indicator in the page chrome and the explanation shown in place of
 * anything that needs it. How the view is unlocked is worded only in `unlockHow`, `unlockAction`
 * and `unlocked`, so a change of method touches those three strings and the unlock component.
 */
export const adminViewEnglish = {
    indicator: {
        label: 'Admin view',
        on: 'Admin view on',
        off: 'Admin view off',
        onDetail: 'You can see and change admin-only parts of this workspace.',
        offDetail: 'Admin-only parts of this workspace are hidden or read-only.',
    },
    locked: {
        title: 'Hidden: {{surface}}',
        why: 'It is part of the admin view, which is off in this browser tab. The feature is built; it appears here once you unlock the admin view.',
        whyRefused: 'The admin view is on, but the server did not allow this part for this session. The feature is built; check your access, then try again.',
    },
    unlockHow: 'Unlocking asks for the admin key in this browser tab. The key is kept for this tab only, so a new tab starts locked.',
    unlockAbove: 'Use Unlock admin view at the top of this page; it covers every section here.',
    unlockAction: 'Unlock admin view',
    unlocked: 'Admin view is on.',
    readOnlyRefused: 'This session can only read. Changes are not allowed.',
    agentSession: {
        indicator: 'Read-only admin view (agent)',
        indicatorDetail: 'An agent is looking at admin screens with its own key. Nothing can be changed in this session.',
        title: 'Read-only admin view (agent)',
        body: 'This browser session belongs to the agent {{name}}. It shows admin screens with secrets withheld, and the server turns away every change.',
        expiry: 'It ends at {{time}} and is not renewed.',
        lockedWhy: 'This read-only agent session does not show it and cannot unlock the admin view.',
        unlockUnavailable: 'A read-only agent session cannot unlock the admin view.',
        keyEntryUnavailable: 'A read-only agent session cannot take an admin key. Sign out to end the session.',
        writeRefused: 'This is a read-only admin view for an agent. Changes are not allowed.',
    },
    surfaces: {
        connect: { name: 'Connecting an agent', hidden: 'The steps for connecting an agent and editing its runtime.' },
        models: { name: 'The model catalog and bindings', hidden: 'The catalog of models and the bindings that give each agent its models. An agent key with planning:read scope can view them but not change them.' },
        members: { name: 'Agent models and connection states', hidden: 'Each agent\'s model and connection state, and actors without a profile. Those columns show Unknown until then.' },
        memberConnection: { name: 'This agent\'s connection steps', hidden: 'The steps that finish connecting this agent, and its model and connection state.' },
        profileLink: { name: 'Linking a profile', hidden: 'Choosing a profile for this agent and creating one for it.' },
        setup: { name: 'Agent team setup', hidden: 'The team manifest, its review and apply steps, and the editing controls.' },
        pipeline: { name: 'The agent pipeline', hidden: 'Agent work grouped by stage, with its owners and states.' },
        evidence: { name: 'Run logs and run actions', hidden: 'The audit timeline, the live log of agent runs, and the actions on a run.' },
        snapshots: { name: 'Restoring a snapshot', hidden: 'The Restore control for each snapshot.' },
        settings: { name: 'This settings section', hidden: 'The values and controls of this section.' },
    },
};

export const adminViewRussian = {
    indicator: {
        label: 'Режим администратора',
        on: 'Режим администратора включён',
        off: 'Режим администратора выключен',
        onDetail: 'Вы видите и можете менять разделы рабочего пространства, доступные только администратору.',
        offDetail: 'Разделы рабочего пространства только для администратора скрыты или доступны только для чтения.',
    },
    locked: {
        title: 'Скрыто: {{surface}}',
        why: 'Это часть режима администратора, который выключен в этой вкладке браузера. Функция есть; она появится здесь после включения режима администратора.',
        whyRefused: 'Режим администратора включён, но сервер не разрешил эту часть для текущего сеанса. Функция есть; проверьте свой доступ и повторите.',
    },
    unlockHow: 'Для включения нужен ключ администратора в этой вкладке браузера. Ключ хранится только в этой вкладке, поэтому новая вкладка снова заблокирована.',
    unlockAbove: 'Нажмите «Включить режим администратора» вверху страницы: это открывает все разделы здесь.',
    unlockAction: 'Включить режим администратора',
    unlocked: 'Режим администратора включён.',
    readOnlyRefused: 'Этот сеанс только для чтения. Изменения не разрешены.',
    agentSession: {
        indicator: 'Режим администратора только для чтения (агент)',
        indicatorDetail: 'Агент просматривает разделы администратора со своим ключом. В этом сеансе ничего нельзя изменить.',
        title: 'Режим администратора только для чтения (агент)',
        body: 'Этот сеанс браузера принадлежит агенту {{name}}. Он показывает разделы администратора без секретов, а сервер отклоняет любые изменения.',
        expiry: 'Сеанс закончится в {{time}} и не продлевается.',
        lockedWhy: 'Сеанс агента только для чтения не показывает этот раздел и не может включить режим администратора.',
        unlockUnavailable: 'Сеанс агента только для чтения не может включить режим администратора.',
        keyEntryUnavailable: 'Сеанс агента только для чтения не принимает ключ администратора. Выйдите, чтобы завершить сеанс.',
        writeRefused: 'Это режим администратора только для чтения для агента. Изменения не разрешены.',
    },
    surfaces: {
        connect: { name: 'Подключение агента', hidden: 'Шаги подключения агента и изменения его среды выполнения.' },
        models: { name: 'Каталог моделей и привязки', hidden: 'Каталог моделей и привязки, которые дают каждому агенту его модели. Ключ агента со scope planning:read может их просматривать, но не менять.' },
        members: { name: 'Модели и состояние подключения агентов', hidden: 'Модель и состояние подключения каждого агента, а также участники без профиля. До включения эти столбцы показывают «Неизвестно».' },
        memberConnection: { name: 'Шаги подключения этого агента', hidden: 'Шаги, которые завершают подключение этого агента, его модель и состояние подключения.' },
        profileLink: { name: 'Привязка профиля', hidden: 'Выбор профиля для этого агента и создание нового профиля.' },
        setup: { name: 'Настройка команды агентов', hidden: 'Манифест команды, шаги проверки и применения и элементы редактирования.' },
        pipeline: { name: 'Конвейер агентов', hidden: 'Работа агентов по этапам, с исполнителями и состояниями.' },
        evidence: { name: 'Логи и действия запусков', hidden: 'Журнал аудита, живой лог запусков агентов и действия над запуском.' },
        snapshots: { name: 'Восстановление снимка', hidden: 'Кнопка «Восстановить» у каждого снимка.' },
        settings: { name: 'Этот раздел настроек', hidden: 'Значения и элементы управления этого раздела.' },
    },
};
