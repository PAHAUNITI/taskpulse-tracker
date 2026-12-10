/* Доменные контракты, матрица переходов Kanban и расчёты Burndown (SSOT sync с Python-ядром) */

export const STATUS_LIST = [
  { id: 'BACKLOG', label: 'Backlog' },
  { id: 'TODO', label: 'To Do' },
  { id: 'IN_PROGRESS', label: 'In Progress' },
  { id: 'CODE_REVIEW', label: 'Code Review' },
  { id: 'DONE', label: 'Done' },
];

export const PRIORITY_META = {
  CRITICAL: { label: 'Critical', icon: 'flame', badgeClass: 'badge-danger' },
  HIGH: { label: 'High', icon: 'arrowUp', badgeClass: 'badge-warn' },
  MEDIUM: { label: 'Medium', icon: 'minus', badgeClass: '' },
  LOW: { label: 'Low', icon: 'arrowDown', badgeClass: '' },
};

export const TYPE_META = {
  FEATURE: 'Feature',
  BUG: 'Bug',
  REFACTOR: 'Refactor',
  TASK: 'Task',
};

export const ROLE_META = {
  ADMINISTRATOR: { label: 'Administrator', canMutate: true, canConfigWip: true },
  TEAM_LEAD: { label: 'Team Lead', canMutate: true, canConfigWip: true },
  DEVELOPER: { label: 'Developer', canMutate: true, canConfigWip: false },
  OBSERVER: { label: 'Observer', canMutate: false, canConfigWip: false },
};

/* Точное соответствие VALID_STATUS_TRANSITIONS из src/domain/contracts.py */
export const VALID_STATUS_TRANSITIONS = {
  BACKLOG: ['TODO'],
  TODO: ['IN_PROGRESS', 'BACKLOG'],
  IN_PROGRESS: ['CODE_REVIEW', 'TODO'],
  CODE_REVIEW: ['DONE', 'IN_PROGRESS'],
  DONE: ['IN_PROGRESS'],
};

export const LIMITS = {
  MIN_TITLE_LEN: 3,
  MAX_TITLE_LEN: 200,
  MAX_DESC_LEN: 2000,
  MIN_EST_HOURS: 0.02,
  MAX_EST_HOURS: 1000,
  MIN_WORKLOG_MIN: 1,
  MAX_WORKLOG_MIN: 1440,
};

export function getAllowedTargets(status) {
  return VALID_STATUS_TRANSITIONS[status] || [];
}

export function calculateTaskProgress(spentMinutes, estimatedMinutes) {
  if (!estimatedMinutes || estimatedMinutes <= 0) {
    return 0;
  }
  const pct = (spentMinutes / estimatedMinutes) * 100;
  return Math.round(Math.min(100, Math.max(0, pct)) * 10) / 10;
}

export function calculateSprintBurndown(tasks, capacityHours) {
  const safeCap = Math.max(0, Number(capacityHours) || 0);
  let plannedMin = 0;
  let spentMin = 0;
  let remainingMin = 0;
  let completedEstMin = 0;
  let completedTasks = 0;

  for (const task of tasks) {
    plannedMin += task.estimatedMinutes;
    spentMin += task.spentMinutes;
    remainingMin += task.remainingMinutes;
    if (task.status === 'DONE') {
      completedTasks += 1;
      completedEstMin += task.estimatedMinutes;
    }
  }

  const completionRate =
    plannedMin > 0 ? Math.round((completedEstMin / plannedMin) * 1000) / 10 : 0;
  const effortRate =
    plannedMin > 0 ? Math.round(Math.min(100, (spentMin / plannedMin) * 100) * 10) / 10 : 0;

  return {
    plannedHours: Math.round((plannedMin / 60) * 100) / 100,
    spentHours: Math.round((spentMin / 60) * 100) / 100,
    remainingHours: Math.round((remainingMin / 60) * 100) / 100,
    capacityHours: Math.round(safeCap * 100) / 100,
    completedTasks,
    totalTasks: tasks.length,
    completionRate,
    effortRate,
  };
}
