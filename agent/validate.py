import time, os

class Validator:
    def __init__(self, exec_layer, audit_dir="audit"):
        self.exec = exec_layer
        self.audit_dir = audit_dir
        os.makedirs(audit_dir, exist_ok=True)

    async def audit(self, label: str):
        ts = int(time.time())
        path = os.path.join(self.audit_dir, f"{ts}_{label}.png")
        await self.exec.screenshot(path)
        return path

    async def confirm_success(self, success_texts):
        seen = await self.exec.wait_for_any_text(success_texts, timeout=8000)
        snap = await self.audit("post-action")
        return (seen is not None, seen, snap)
      
    async def confirm_absence(self, absence_texts):
        seen = await self.exec.wait_for_any_text(absence_texts, timeout=8000)
        snap = await self.audit("post-action-absence-check")
        return (seen is None, seen, snap)
# (Validation of action success)