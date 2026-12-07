import { test, expect, type Page } from '@playwright/test'

const ROUTES = ['/', '/hardware', '/software', '/bom', '/architecture', '/downloads']

async function assertZeroHorizontalOverflow(page: Page, route: string) {
  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth
  }))
  expect(
    metrics.scrollWidth,
    `Horizontal overflow detected on ${route}: scrollWidth=${metrics.scrollWidth} > innerWidth=${metrics.innerWidth}`
  ).toBeLessThanOrEqual(metrics.innerWidth + 1)
}

test.describe('VitePress Showcase E2E & Layout Stability Audit', () => {
  for (const route of ROUTES) {
    test(`renders ${route} cleanly with zero horizontal overflow`, async ({ page }) => {
      const response = await page.goto(route, { waitUntil: 'networkidle' })
      expect(response?.ok()).toBeTruthy()
      await assertZeroHorizontalOverflow(page, route)
    })
  }

  test('Home and Hardware pages load all CAD renders without broken images', async ({ page }) => {
    for (const route of ['/', '/hardware']) {
      await page.goto(route, { waitUntil: 'networkidle' })
      const brokenImages = await page.evaluate(() => {
        const imgs = Array.from(document.querySelectorAll('img')) as HTMLImageElement[]
        return imgs.filter((img) => !img.complete || img.naturalWidth === 0).map((img) => img.src)
      })
      expect(brokenImages, `Broken images on ${route}: ${brokenImages.join(', ')}`).toEqual([])
    }
  })

  test('Downloads catalog exposes all 7 STLs, 8 STEPs, GLB, and ChArUco SVG', async ({ page }) => {
    await page.goto('/downloads', { waitUntil: 'networkidle' })
    await expect(page.locator('a[download$=".stl"]')).toHaveCount(7)
    await expect(page.locator('a[download$=".step"]')).toHaveCount(8)
    await expect(page.locator('a[download="wyze_scanner_assembly.glb"]')).toBeVisible()
    await expect(page.locator('a[download="charuco_platter_160mm.svg"]')).toBeVisible()
  })
})
