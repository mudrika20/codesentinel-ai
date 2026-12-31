import { expect, test } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.beforeEach(async ({ page }) => {
  await page.route('**/api/v1/**', route => route.fulfill({ status: 503, contentType: 'application/json', body: '{"error":{"code":"unavailable"}}' }));
  await page.goto('/#review-demo');
  await expect(page.getByRole('heading', { name: 'Review workspace', exact: true })).toBeVisible();
  await expect(page.getByRole('checkbox')).toHaveCount(2);
});

test('labels simulated data, filters findings, and restores history after refresh', async ({ page }) => {
  await expect(page.getByText('Synthetic findings and simulated publication.', { exact: false })).toBeVisible();
  await page.getByLabel('Severity', { exact: true }).selectOption('warning');
  await expect(page.getByRole('checkbox')).toHaveCount(1);
  await page.getByLabel('Find in findings').fill('missing-file');
  await expect(page.getByText('No findings match these filters.')).toBeVisible();
  await page.reload();
  await expect(page.getByRole('checkbox')).toHaveCount(2);
  await page.getByRole('button', { name: /Completed/ }).last().click();
  await expect(page.getByText('This review is for an older commit.', { exact: false })).toBeVisible();
});

test('confirmation traps focus, cancels with Escape and restores focus without publication', async ({ page }) => {
  await page.getByRole('checkbox').first().check();
  await page.getByRole('button', { name: 'Review selected comments' }).click();
  const dialog = page.getByRole('dialog');
  await expect(dialog).toBeVisible();
  await expect(dialog.getByText('example/atlas-ui · PR #42')).toBeVisible();
  await expect(dialog.getByRole('button', { name: 'Cancel', exact: true })).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  expect(await dialog.evaluate(element => element.contains(document.activeElement))).toBeTruthy();
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Review selected comments' })).toBeFocused();
  await expect(page.getByRole('region', { name: 'Publication outcomes' })).toHaveCount(0);
});

test('publication requires confirmation, blocks double submission and persists outcomes', async ({ page }) => {
  let writes = 0;
  page.on('request', request => { if (request.method() === 'POST') writes++; });
  await page.getByRole('button', { name: 'Select visible findings' }).click();
  await page.getByRole('button', { name: 'Review selected comments' }).click();
  await page.getByRole('button', { name: 'Simulate publication', exact: true }).evaluate(button => {
    (button as HTMLButtonElement).click(); (button as HTMLButtonElement).click();
  });
  await expect(page.getByRole('heading', { name: 'Simulated publication outcomes' })).toBeVisible();
  await expect(page.getByRole('checkbox').first()).toBeDisabled();
  const receipts = await page.evaluate(() => {
    const key = Object.keys(sessionStorage).find(key => key.startsWith('codesentinel.review-demo.v1:'))!;
    return Object.keys(JSON.parse(sessionStorage.getItem(key)!).receipts).length;
  });
  expect(receipts).toBe(1); expect(writes).toBe(0);
  await page.reload();
  await expect(page.getByRole('checkbox').first()).toBeDisabled();
});

test('partial publication keeps successful findings disabled and failed findings selected', async ({ page }) => {
  await page.getByLabel('Review scenario').selectOption('partial');
  await page.getByRole('button', { name: 'Select visible findings' }).click();
  await page.getByRole('button', { name: 'Review selected comments' }).click();
  await page.getByRole('button', { name: 'Simulate publication', exact: true }).click();
  await expect(page.getByText('keyboard: failed', { exact: true })).toBeVisible();
  await expect(page.getByRole('checkbox').first()).toBeDisabled();
  await expect(page.getByRole('checkbox').last()).toBeChecked();
  await page.getByRole('button', { name: 'Review selected comments' }).click();
  await page.getByRole('button', { name: 'Simulate publication', exact: true }).click();
  await expect(page.getByText('keyboard: failed', { exact: true })).toBeVisible();
  await expect(page.getByRole('checkbox').first()).toBeDisabled();
});

test('queued review progresses and older history cannot publish', async ({ page }) => {
  await page.getByLabel('Review scenario').selectOption('progress');
  await page.getByRole('button', { name: 'Reset this demo' }).click();
  await expect(page.locator('.review-status')).toContainText('Queued');
  await expect(page.locator('.review-status')).toContainText('In progress', { timeout: 5000 });
  await expect(page.locator('.review-status')).toContainText('Completed', { timeout: 7000 });
  await expect(page.getByRole('checkbox')).toHaveCount(2);
});

test('stale, failed, empty and quota states do not pretend success', async ({ page }) => {
  await page.getByLabel('Review scenario').selectOption('stale');
  await expect(page.getByRole('checkbox').first()).toBeDisabled();
  await expect(page.getByText('Publication is blocked.', { exact: false })).toBeVisible();
  await page.getByLabel('Review scenario').selectOption('failed');
  await expect(page.getByText('The mock reviewer stopped', { exact: false })).toBeVisible();
  await page.getByLabel('Review scenario').selectOption('empty');
  await expect(page.getByText('Review completed with no findings.', { exact: false })).toBeVisible();
  await page.getByLabel('Review scenario').selectOption('quota');
  await expect(page.getByText('Review quota reached.', { exact: false })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Retry review request' })).toBeDisabled();
});

test('untrusted findings render as text and browser storage failures are recoverable', async ({ page }) => {
  const dialogs: string[] = [];
  page.on('dialog', async dialog => { dialogs.push(dialog.message()); await dialog.dismiss(); });
  await page.getByLabel('Review scenario').selectOption('unsafe');
  await expect(page.getByText('<script>alert("untrusted model output")</script>', { exact: true })).toBeVisible();
  await expect(page.locator('.finding-card img, .finding-card script, .finding-card a')).toHaveCount(0);
  expect(dialogs).toEqual([]);
  await page.evaluate(() => {
    for (const key of Object.keys(sessionStorage)) if (key.startsWith('codesentinel.review-demo.v1:')) sessionStorage.setItem(key, 'invalid');
  });
  await page.reload();
  await expect(page.getByText('Saved demo data is invalid.', { exact: false })).toBeVisible();
  await page.getByRole('button', { name: 'Reset this demo' }).click();
  await expect(page.getByRole('checkbox')).toHaveCount(2);
});

test('desktop, narrow mobile, reduced motion and confirmation have no automated accessibility violations', async ({ page }) => {
  await expect(page.getByRole('checkbox')).toHaveCount(2);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.setViewportSize({ width: 320, height: 800 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.getByRole('checkbox').first().check();
  await page.getByRole('button', { name: 'Review selected comments' }).click();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});

test('controlled account journey keeps real PR metadata separate from unavailable reviews and signs out safely', async ({ page }) => {
  let signedIn = false, loggedOut = false, unexpectedReviewRequests = 0;
  await page.route('**/api/v1/**', async route => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    const headers = { 'Access-Control-Allow-Origin': 'http://localhost:4173', 'Access-Control-Allow-Credentials': 'true',
      'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'X-CSRF-Token' };
    if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    if (path.endsWith('/auth/github/login')) {
      signedIn = true;
      return route.fulfill({ status: 303, headers: { Location: 'http://localhost:4173/#repositories' } });
    }
    if (path.endsWith('/auth/session')) return route.fulfill({ status: signedIn ? 200 : 401, headers,
      json: signedIn ? { user: { id: 'fixture-user', github_id: 1, login: 'fixture-contributor' },
        expires_at: new Date(Date.now() + 3600000).toISOString(), csrf_token: 'synthetic-csrf' } : {} });
    if (path.endsWith('/auth/logout')) {
      expect(request.method()).toBe('POST');
      expect(request.headers()['x-csrf-token']).toBe('synthetic-csrf');
      signedIn = false; loggedOut = true;
      return route.fulfill({ status: 204, headers });
    }
    const items = path.endsWith('/installations') ? [{ id: 'fixture-install', account_login: 'fixture-org' }] :
      path.endsWith('/repositories') ? [{ id: 'fixture-repo', full_name: 'fixture-org/live-repo' }] :
      path.endsWith('/pulls') ? [{ id: 'fixture-pr', number: 7, title: 'Live PR fixture', state: 'open', head_sha: 'a'.repeat(40) }] : null;
    if (items) return route.fulfill({ status: 200, headers, json: { items, next_cursor: null } });
    unexpectedReviewRequests++;
    return route.fulfill({ status: 503, headers, json: {} });
  });
  await page.goto('/#workspace');
  await page.getByRole('link', { name: 'Sign in with GitHub', exact: true }).click();
  await page.getByRole('button', { name: 'fixture-org', exact: true }).click();
  await page.getByRole('button', { name: 'fixture-org/live-repo', exact: true }).click();
  await page.getByRole('button', { name: '#7 · Live PR fixture', exact: true }).click();
  await expect(page.getByRole('region', { name: 'Live review availability' })).toContainText('not connected yet');
  await expect(page.locator('.finding-card')).toHaveCount(0);
  await page.getByRole('button', { name: 'Sign out', exact: true }).click();
  await expect(page.getByRole('link', { name: 'Sign in with GitHub', exact: true })).toBeVisible();
  expect(loggedOut).toBeTruthy(); expect(unexpectedReviewRequests).toBe(0);
  await expect(page.getByText('Live PR fixture', { exact: false })).toHaveCount(0);
});
