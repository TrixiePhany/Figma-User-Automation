import asyncio, yaml, os
from agent.intent import IntentLayer, IntentHint
from agent.execution import ExecutionLayer
from agent.validate import Validator

FIGMA_EMAIL = os.environ.get("FIGMA_EMAIL")
FIGMA_PASSWORD = os.environ.get("FIGMA_PASSWORD")

with open("apps/figma.yaml") as f:
    CFG = yaml.safe_load(f)

async def navigate_to_members(exec: ExecutionLayer, intent: IntentLayer):
    html = await exec.inner_html()
    # Click through Admin → Organization → Members (best-effort)
    await exec.find_and_click_text_any(CFG["nav"]["to_members"]["candidates"])
    await exec.page.wait_for_load_state("networkidle")

async def provision_user(email: str, role: str):
    async with ExecutionLayer(headless=True) as ex:
        iv = IntentLayer()
        vd = Validator(ex)

        # 1) Login
        await ex.login(
            CFG["login"]["url"],
            CFG["login"]["email_selector"],
            CFG["login"]["password_selector"],
            CFG["login"]["submit_selector"],
            FIGMA_EMAIL, FIGMA_PASSWORD
        )
        await vd.audit("logged-in")

        # 2) Go to Members
        await navigate_to_members(ex, iv)
        await vd.audit("members-page")

        # 3) Click "Invite/Add members"
        html = await ex.inner_html()
        add_btn = iv.find_button_locator(html, IntentHint(CFG["provision"]["add_member_button_text"]))
        await ex.click(add_btn)
        await vd.audit("invite-dialog-open")

        # 4) Fill email
        html = await ex.inner_html()
        email_input = iv.find_input_by_placeholder(html, CFG["provision"]["email_field_placeholders"])
        await ex.fill(email_input, email)

        # 5) Select role (open role control then pick)
        # Heuristic: press Tab/Enter to open, then click the role text
        await ex.page.keyboard.press("Tab")
        await ex.select_dropdown_by_text(role)

        # 6) Confirm
        html = await ex.inner_html()
        confirm_btn = iv.find_button_locator(html, IntentHint(CFG["provision"]["confirm_button_text"]))
        await ex.click(confirm_btn)

        # 7) Validate
        ok, seen, snap = await vd.confirm_success(CFG["provision"]["success_texts"])
        return {"ok": ok, "signal": seen, "screenshot": snap}

async def deprovision_user(email: str):
    async with ExecutionLayer(headless=True) as ex:
        iv = IntentLayer()
        vd = Validator(ex)

        # 1) Login
        await ex.login(
            CFG["login"]["url"],
            CFG["login"]["email_selector"],
            CFG["login"]["password_selector"],
            CFG["login"]["submit_selector"],
            FIGMA_EMAIL, FIGMA_PASSWORD
        )
        await vd.audit("logged-in")

        # 2) Go to Members
        await navigate_to_members(ex, iv)
        await vd.audit("members-page")

        # 3) Find member via search
        html = await ex.inner_html()
        search_sel = iv.find_input_by_placeholder(html, CFG["deprovision"]["search_user_placeholder"])
        await ex.fill(search_sel, email)
        await ex.page.keyboard.press("Enter")
        await vd.audit("user-search")

        # 4) Open overflow / actions
        opened = await ex.find_and_click_text_any(CFG["deprovision"]["overflow_menu_text"])
        if not opened:
            # fallback: click first kebab/menu role
            await ex.page.locator('button[aria-label*="More"]').first.click()

        # 5) Click Remove/Deactivate
        clicked = await ex.find_and_click_text_any(CFG["deprovision"]["remove_user_text"])
        if not clicked:
            # fallback heuristic
            await ex.page.get_by_text("Remove", exact=False).first.click()
        await vd.audit("remove-dialog")

        # 6) Confirm (look for generic confirm)
        await ex.find_and_click_text_any(["Remove", "Deactivate", "Confirm"])

        # 7) Validate
        ok, seen, snap = await vd.confirm_success(CFG["deprovision"]["success_texts"])
        return {"ok": ok, "signal": seen, "screenshot": snap}

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--action", choices=["provision", "deprovision"], required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--role", default="Viewer")
    args = ap.parse_args()

    if args.action == "provision":
        res = asyncio.run(provision_user(args.email, args.role))
    else:
        res = asyncio.run(deprovision_user(args.email))
    print(res)
# (Playwright) + secure login