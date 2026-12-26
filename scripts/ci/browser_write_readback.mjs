import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { chromium } from 'playwright';

const baseURL = process.env.BROWSER_BASE_URL;
const artifacts = process.env.BROWSER_ARTIFACTS_DIR || '/artifacts';
if (!['http://localhost:4173', 'http://frontend:4173'].includes(baseURL)) throw new Error('Only the disposable frontend is allowed');
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ baseURL, locale: 'en-US' });
const page = await context.newPage();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
try {
  for (let attempt = 0; attempt < 60; attempt += 1) {
    try {
      const projects = await context.request.get('/api/projects', { timeout: 1000 });
      if (projects.ok() && Array.isArray(await projects.json())) break;
      if (attempt === 59) throw new Error(`API not ready: ${projects.status()}`);
    } catch (error) {
      if (attempt === 59) throw error;
    }
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  if (process.env.WORKCHORD_FIXTURE_NONCE) {
    const fixture = await context.request.get('/api/auth/me');
    assert.equal(fixture.headers()['x-workchord-fixture'], process.env.WORKCHORD_FIXTURE_NONCE);
  }
  await page.goto('/projects');
  await page.getByRole('heading', { name: 'Projects', exact: true }).waitFor();
  await page.getByRole('link', { name: 'Orchard', exact: true }).waitFor();
  await page.getByRole('link', { name: 'Harbor', exact: true }).waitFor();
  const name = 'Browser delivery readback';
  await page.getByRole('button', { name: 'New project', exact: true }).click();
  await page.getByRole('textbox', { name: 'Project name', exact: true }).fill(name);
  const teamSelect = page.getByRole('combobox', { name: 'Operating team', exact: true });
  const delivery = teamSelect.getByRole('option', { name: /^Delivery · #\d+$/ });
  const teamId = Number(await delivery.getAttribute('value'));
  assert.ok(Number.isSafeInteger(teamId) && teamId > 0);
  await teamSelect.selectOption(String(teamId));
  const saved = page.waitForResponse(response => response.url().endsWith('/api/projects') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Create project', exact: true }).click();
  const response = await saved;
  assert.equal(response.status(), 201);
  const created = await response.json();
  assert.equal(created.name, name);
  assert.equal(created.effective_team_id, teamId);
  assert.equal(created.effective_team_source, 'override');
  const independent = await browser.newContext({ baseURL, locale: 'en-US' });
  const readback = await independent.request.get(`/api/projects/${created.id}`);
  assert.equal(readback.status(), 200);
  const persisted = await readback.json();
  assert.equal(persisted.name, name);
  assert.equal(persisted.team_override_id, teamId);
  const other = await independent.newPage();
  await other.goto('/projects');
  await other.getByRole('link', { name, exact: true }).waitFor();
  await other.reload();
  await other.getByRole('link', { name, exact: true }).waitFor();
  await other.screenshot({ path: join(artifacts, 'browser-readback.png'), fullPage: true });
  await independent.close();

  // A list of more than 80 rows draws only those near the box that scrolls it. Scrolled to its end it has to
  // show every task and no blank stretch, at phone and desktop width. It gets an iteration of its own.
  const sample = await (await context.request.get('/api/iterations/1')).json();
  const longIterationResponse = await context.request.post('/api/iterations', {
    data: { name: 'Long list', start_date: '2026-02-02', end_date: '2026-02-27', calendar_id: sample.calendar_id, project_id: sample.project_id },
  });
  assert.ok(longIterationResponse.ok(), await longIterationResponse.text());
  const longList = await longIterationResponse.json();
  const longTitles = Array.from({ length: 90 }, (_, index) => `Long list task ${index + 1}`);
  // One import makes them all, in this order.
  const imported = await context.request.post(`/api/iterations/${longList.id}/tasks/import`,
    { data: { text: longTitles.map(title => `- ${title}`).join('\n'), expected_revision: longList.revision } });
  assert.ok(imported.ok(), await imported.text());
  assert.equal((await imported.json()).task_count, longTitles.length);
  for (const viewport of [{ width: 320, height: 800 }, { width: 1280, height: 800 }]) {
    const touch = viewport.width < 640;
    const sized = await browser.newContext({ baseURL, locale: 'en-US', viewport, hasTouch: touch, isMobile: touch });
    const list = await sized.newPage();
    list.on('pageerror', error => errors.push(error.message));
    await list.goto(`/tasks?iteration=${longList.id}`);
    const first = list.getByRole('button', { name: longTitles[0], exact: true });
    await first.waitFor();
    const walk = await list.evaluate(async () => {
      // What scrolls the list is found, not assumed: the nearest box around a row with something to scroll.
      let box = document.querySelector('[data-task-row]').parentElement;
      while (box && !(box.scrollHeight > box.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(box).overflowY))) box = box.parentElement;
      const seen = new Set();
      let blank = 0;
      // More than the quick add row and a group heading, or the padding under the list, leave free.
      for (let step = 0; step < 60 && blank <= 150; step += 1) {
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const view = box.getBoundingClientRect();
        let covered = view.top;
        for (const row of box.querySelectorAll('[data-task-row]')) {
          const rect = row.getBoundingClientRect();
          if (rect.bottom <= view.top || rect.top >= view.bottom) continue;
          seen.add(row.dataset.taskRow);
          blank = Math.max(blank, rect.top - covered);
          covered = Math.max(covered, rect.bottom);
        }
        blank = Math.max(blank, view.bottom - covered);
        if (box.scrollTop + box.clientHeight >= box.scrollHeight - 1) break;
        box.scrollTop += box.clientHeight / 2;
      }
      box.scrollTop = 0;
      return { tasksSeen: seen.size, blankStretch: blank > 150 };
    });
    assert.deepEqual(walk, { tasksSeen: longTitles.length, blankStretch: false }, `${viewport.width} px: ${JSON.stringify(walk)}`);

    // End reaches the last task from the first one. On a phone a second press scrolls the page header away too.
    await first.focus();
    const firstRow = await first.evaluate(button => button.closest('[data-task-row]').dataset.taskRow);
    let lastShown = false;
    for (let press = 0; press < 3 && !lastShown; press += 1) {
      await list.keyboard.press('End');
      lastShown = await list.evaluate(async title => {
        for (let frame = 0; frame < 45; frame += 1) {
          await new Promise(resolve => requestAnimationFrame(resolve));
          const rect = document.querySelector(`[data-task-row] button[title="${title}"]`)?.getBoundingClientRect();
          if (rect && rect.top >= 0 && rect.bottom <= window.innerHeight) return true;
        }
        return false;
      }, longTitles.at(-1));
    }
    assert.equal(lastShown, true, `End does not reach the last task at ${viewport.width} px`);
    // The row that was left behind keeps the focus, so Tab goes on from it.
    await list.keyboard.press('Tab');
    // Asked of the focused element: without the row there would be nothing left to look up.
    assert.equal(await list.evaluate(() => document.activeElement.closest('[data-task-row]')?.dataset.taskRow ?? null), firstRow,
      `the focus left the first row at ${viewport.width} px`);
    await sized.close();
  }
  const removed = await context.request.delete(`/api/iterations/${longList.id}`);
  assert.ok(removed.ok(), await removed.text());

  // Below 640 px a task row gives a nested title the first line; the unit suite has no layout to show it.
  const iterationTasks = '/api/iterations/1/tasks';
  const parentTask = (await (await context.request.get(iterationTasks)).json()).find(task => task.title === 'Parent');
  const nested = parentTask.children[0];
  const nestedTitle = 'Collect the booking numbers from every regional office before Friday';
  const added = await context.request.post(iterationTasks, { data: { title: nestedTitle, parent_id: nested.id, project_id: nested.project_id, priority: 2 } });
  assert.ok(added.ok(), await added.text());
  const phone = await browser.newContext({ baseURL, locale: 'en-US', viewport: { width: 320, height: 800 }, hasTouch: true, isMobile: true });
  const small = await phone.newPage();
  small.on('pageerror', error => errors.push(error.message));
  await small.goto('/tasks?iteration=1');
  const title = small.getByRole('button', { name: nestedTitle, exact: true });
  // Attached, not visible: a title squeezed to no width must fail the layout assertion below, not the wait.
  await title.waitFor({ state: 'attached' });
  const row = small.locator('[data-task-row]').filter({ has: title });
  const layout = await title.evaluate(button => {
    const words = button.querySelector('[data-title-text]') ?? button;
    const box = words.getBoundingClientRect();
    const range = document.createRange();
    range.setStart(words.firstChild, 0);
    range.setEnd(words.firstChild, words.textContent.split(' ').slice(0, 3).join(' ').length);
    return {
      firstThreeWordsShown: box.width > 0 && [...range.getClientRects()].every(rect => rect.right <= box.right + 1 && rect.bottom <= box.bottom + 1),
      pageOverflow: document.documentElement.scrollWidth - window.innerWidth,
      // The list scrolls in a box of its own, so a row that is too wide does not show in the page width.
      rowsTooWide: [...document.querySelectorAll('[data-task-row]')]
        .filter(element => element.scrollWidth > element.clientWidth || element.getBoundingClientRect().right > window.innerWidth).length,
    };
  });
  await small.screenshot({ path: join(artifacts, 'browser-narrow-rows.png'), fullPage: true });
  assert.deepEqual(layout, { firstThreeWordsShown: true, pageOverflow: 0, rowsTooWide: 0 });

  // Tab goes through the row in the order it is seen, and every stop takes a 44 px touch.
  await row.getByRole('checkbox').focus();
  const stops = [];
  while (stops.length < 10 && await row.evaluate(element => element.contains(document.activeElement))) {
    stops.push(await small.evaluate(() => {
      const control = document.activeElement.closest('label') ?? document.activeElement;
      const { left, top, width, height } = control.getBoundingClientRect();
      const middle = top + height / 2;
      // What a finger hits 21 px above and below the centre, which also counts a hit area larger than the drawn control.
      const tall = [middle - 21, middle + 21].every(y => control.contains(document.elementFromPoint(left + width / 2, y)));
      return { name: document.activeElement.getAttribute('aria-label') ?? document.activeElement.textContent, left, middle, width, tall };
    }));
    await small.keyboard.press('Tab');
  }
  assert.deepEqual(stops.map(stop => stop.name), [
    `Select: ${nestedTitle}`, nestedTitle, `Status: Planned: ${nestedTitle}`, 'Needs definition', `Actions for ${nestedTitle}`,
  ]);
  for (const [index, stop] of stops.entries()) {
    assert.ok(stop.width >= 44 && stop.tall, `${stop.name} takes less than a 44 px touch`);
    const before = stops[index - 1];
    if (before) assert.ok(stop.middle > before.middle + 20 || stop.left > before.left, `${stop.name} is focused after ${before.name} but stands before it`);
  }

  // The list of what is missing opens across the narrow row and stays on the screen.
  await row.getByRole('button', { name: 'Needs definition', exact: true }).click();
  const reasons = await row.getByRole('region').boundingBox();
  assert.ok(reasons.x >= 0 && reasons.x + reasons.width <= 320, `the reasons list spans ${reasons.x} to ${reasons.x + reasons.width}`);
  await small.keyboard.press('Escape');

  // Widening past the breakpoint and back moves the controls; the focused one keeps the focus.
  const status = row.getByRole('button', { name: `Status: Planned: ${nestedTitle}`, exact: true });
  for (const control of [title, status]) {
    await control.focus();
    for (const width of [900, 320]) {
      await small.setViewportSize({ width, height: 800 });
      // The row is one 44 px line when wide and two when narrow; wait for the new shape.
      await small.waitForFunction(([element, wide]) => (element.getBoundingClientRect().height < 60) === wide,
        [await row.elementHandle(), width > 639]);
      assert.equal(await control.evaluate(element => element === document.activeElement), true, `focus is lost at ${width} px`);
      if (width > 639) {
        assert.deepEqual(await row.evaluate(element => [getComputedStyle(element).flexWrap, element.getBoundingClientRect().height]), ['nowrap', 44]);
      }
    }
  }
  // The criteria of a closed, accepted task: below 640 px the badge stands above its criterion, which keeps the
  // card's width; from 640 px it stands beside it. The unit suite has no layout to show either.
  const drafted = await context.request.post(iterationTasks, { data: { title: 'Accepted step order', project_id: nested.project_id } });
  assert.ok(drafted.ok(), await drafted.text());
  let accepted = await drafted.json();
  // Criterion text and evidence can be one long word, such as a path; neither may make a panel scroll sideways.
  const longWord = 'Konfigurationsparameterueberpruefungsergebnisdokumentationxy';
  const criteria = [
    { id: 'written', text: `The new step order is written down: ${longWord}` },
    { id: 'read', text: `Support has read the order: ${longWord}` },
  ];
  const briefed = await context.request.put(`/api/tasks/${accepted.id}/brief`, { data: { expected_version: accepted.version, brief: { acceptance_criteria: criteria } } });
  assert.ok(briefed.ok(), await briefed.text());
  accepted = await briefed.json();
  const progressed = await context.request.post(`/api/tasks/${accepted.id}/progress`, { data: { expected_version: accepted.version, criteria: [
    { criterion_id: 'written', criterion_revision: 1, state: 'completed', evidence: longWord },
  ] } });
  assert.ok(progressed.ok(), await progressed.text());
  const reading = await phone.newPage();
  reading.on('pageerror', error => errors.push(error.message));
  let language = 'en';
  await reading.route('**/api/auth/me', async route => {
    const answer = await route.fetch();
    await route.fulfill({ response: answer, json: { ...await answer.json(), ui_language: language } });
  });
  // Accepting needs an independent reviewer, and only the layout is checked here, so the answer states the outcome.
  await reading.route(`**/api/tasks/${accepted.id}/detail*`, async route => {
    const answer = await route.fetch();
    const detail = await answer.json();
    await route.fulfill({ response: answer, json: { ...detail, task: { ...detail.task, status: 'closed', accepted_at: new Date().toISOString() } } });
  });
  const badges = { en: ['Met', 'Accepted without per-criterion evidence'], ru: ['Выполнен', 'Принято без доказательств по критерию'] };
  const histories = { en: 'Criterion evidence history', ru: 'История подтверждений критериев' };
  for (language of ['en', 'ru']) {
    for (const part of ['brief', 'work']) {
      for (const width of [320, 1280]) {
        const place = `${part}, ${language}, ${width} px`;
        await reading.setViewportSize({ width, height: 800 });
        await reading.goto(`/tasks?iteration=1&task=${accepted.id}&part=${part}`);
        const list = reading.getByRole('list').filter({ has: reading.getByText(badges[language][1], { exact: true }) });
        await list.waitFor();
        // Work & review shows the recorded evidence and wording above the list, once its own reads answer.
        if (part === 'work') await reading.getByRole('region', { name: histories[language], exact: true }).getByText(longWord, { exact: true }).waitFor();
        const shown = await list.evaluate((element, texts) => {
          let panel = element.parentElement;
          while (!/(auto|scroll)/.test(getComputedStyle(panel).overflowY)) panel = panel.parentElement;
          return {
            panelOverflow: panel.scrollWidth - panel.clientWidth,
            overflow: element.scrollWidth - element.clientWidth,
            rows: [...element.children].map((item, index) => {
              const badge = item.firstElementChild;
              const column = badge.nextElementSibling;
              const style = getComputedStyle(item);
              const content = item.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
              const [mark, words] = [badge.getBoundingClientRect(), column.getBoundingClientRect()];
              return {
                badge: badge.textContent, text: column.firstElementChild.textContent === texts[index],
                above: mark.bottom <= words.top && Math.abs(words.width - content) <= 1,
                beside: mark.right <= words.left && Math.abs(mark.top - words.top) <= 4,
              };
            }),
          };
        }, criteria.map(criterion => criterion.text));
        await list.evaluate(element => element.scrollIntoView({ block: 'center' }));
        await reading.screenshot({ path: join(artifacts, `browser-accepted-${part}-${language}-${width}.png`) });
        assert.deepEqual(shown, {
          panelOverflow: 0,
          overflow: 0,
          rows: badges[language].map(badge => ({ badge, text: true, above: width < 640, beside: width >= 640 })),
        }, place);
      }
    }
  }
  await phone.close();

  assert.deepEqual(errors, []);
  await writeFile(join(artifacts, 'browser.json'), JSON.stringify({
    status: 'passed', browser: browser.version(), node: process.version,
    renderedFixtureProjects: ['Orchard', 'Harbor'], createdProject: created.id,
    writeStatus: response.status(), independentReadStatus: readback.status(), reloadVerified: true,
    narrowRows: { width: 320, focusStops: stops.length },
    acceptedCriteria: { widths: [320, 1280], languages: ['en', 'ru'], panels: ['brief', 'work'] },
    longList: { tasks: longTitles.length, widths: [320, 1280] },
  }, null, 2));
} catch (error) {
  await page.screenshot({ path: join(artifacts, 'browser-failure.png'), fullPage: true }).catch(() => {});
  throw error;
} finally {
  await browser.close();
}
