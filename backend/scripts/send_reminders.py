"""Email the owners of late actions in one organization. Run it once a day, in the morning.

Usage (from backend/):
    uv run python -m scripts.send_reminders --workspace demo
Needs SMTP_URL, EMAIL_FROM and APP_URL (.env.example). With SMTP_URL empty it sends nothing; with
SMTP_URL=log it writes the subjects to the log and counts them as sent. Safe to run twice.
"""

import argparse
import asyncio

from app.core.config import Settings, get_settings
from app.core.db import make_engine, make_sessionmaker, tenant_transaction, unscoped_transaction
from app.core.logging import configure_logging
from app.core.mail import make_mailer
from app.core.tenancy import TenantContext
from app.modules.ncr.reminders import Run, remind
from app.modules.tenancy import service as tenancy


async def run(workspace: str, settings: Settings) -> Run:
    mailer = make_mailer(settings)
    if mailer is None:
        raise SystemExit("Email is off: set SMTP_URL first. Nothing was sent.")
    engine = make_engine(settings.database_url)
    sessions = make_sessionmaker(engine)
    try:
        async with unscoped_transaction(sessions) as s:
            tenant_id = await tenancy.tenant_for_slug(s, workspace)
        if tenant_id is None:
            raise SystemExit(f"no workspace '{workspace}'")
        async with tenant_transaction(sessions, TenantContext.of(tenant_id)) as s:
            plants = await tenancy.staffed_plants(s)
        ctx = TenantContext.of(tenant_id, plants)
        return await remind(sessions, ctx, mailer, app_url=settings.app_url)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workspace", required=True, help="tenant slug, e.g. demo")
    args = parser.parse_args()
    settings = get_settings()
    configure_logging(settings.log_level)
    got = asyncio.run(run(args.workspace, settings))
    print(
        f"sent {got.sent}, failed {got.failed}, sent before {got.already}, "
        f"no email address {got.no_email}"
    )
    if got.failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
