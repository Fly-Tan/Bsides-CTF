await page.locator('#review-message').focus()
await page.keyboard.press('Tab')
async with page.expect_response(lambda r: r.request.method == 'POST'
        and r.url.endswith(f'/staff/cases/{int(case_id)}/respond')):
    await page.keyboard.press('Enter')
