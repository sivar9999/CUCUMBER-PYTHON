import os
from pathlib import Path
from datetime import datetime

def before_scenario(context, scenario):
    # Any setup before each scenario can go here
    pass


def _safe_filename(s: str) -> str:
    # Create a filename-safe string from scenario name
    keepchars = (" ".join(["-", "_", "."]).strip() + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    return ''.join(c if c.isalnum() or c in '-._' else '_' for c in s)


def after_scenario(context, scenario):
    # Capture screenshot after each scenario (helpful for debugging)
    reports_dir = Path(__file__).resolve().parent.parent / 'reports'
    screenshots_dir = reports_dir / 'screenshots'
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    if hasattr(context, 'driver') and context.driver:
        try:
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            name = _safe_filename(scenario.name)
            screenshot_name = f"{name}_{ts}.png"
            screenshot_path = screenshots_dir / screenshot_name
            context.driver.save_screenshot(str(screenshot_path))
            # store path on context for potential use elsewhere
            scenario._screenshot = str(screenshot_path)
        except Exception:
            # don't let screenshot failures mask test results
            pass

        try:
            context.driver.quit()
        except Exception:
            pass