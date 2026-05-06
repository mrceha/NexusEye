# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Background Scan Tasks
"""
import asyncio
import logging
from datetime import datetime

from backend.workers.celery_app import celery_app
from backend.scanner.engine import ScanEngine
from backend.config import get_settings

settings = get_settings()
logger = logging.getLogger("nexuseye.tasks")


def run_async(coro):
    """Run async code in a sync context (Celery)."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


@celery_app.task(bind=True, name="nexuseye.scan")
def execute_scan(self, scan_id: str, targets: str, ports: str = None,
                 scan_type: str = "standard", user_id: str = None):
    """Execute a scan as a background Celery task."""
    logger.info(f"Starting scan task: {scan_id}")

    engine = ScanEngine()

    async def _run():
        # Update scan status to running
        from backend.models.database import async_session, Scan
        from sqlalchemy import select
        import uuid

        async with async_session() as session:
            result = await session.execute(
                select(Scan).where(Scan.id == uuid.UUID(scan_id))
            )
            scan = result.scalar_one_or_none()
            if scan:
                scan.status = "running"
                scan.started_at = datetime.utcnow()
                scan.celery_task_id = self.request.id
                await session.commit()

        # Progress callback
        async def on_progress(scanned, total, current_ip, devices_found):
            self.update_state(state="PROGRESS", meta={
                "scanned": scanned, "total": total,
                "current_ip": current_ip, "devices_found": devices_found,
                "progress": round((scanned / total) * 100, 1) if total > 0 else 0,
            })
            # Update DB
            async with async_session() as session:
                result = await session.execute(
                    select(Scan).where(Scan.id == uuid.UUID(scan_id))
                )
                scan = result.scalar_one_or_none()
                if scan:
                    scan.scanned_hosts = scanned
                    scan.total_hosts = total
                    scan.devices_found = devices_found
                    await session.commit()

        try:
            devices = await engine.run_scan(
                targets=targets, ports=ports, scan_type=scan_type,
                progress_callback=on_progress, scan_id=scan_id,
            )

            # Update scan status to completed
            async with async_session() as session:
                result = await session.execute(
                    select(Scan).where(Scan.id == uuid.UUID(scan_id))
                )
                scan = result.scalar_one_or_none()
                if scan:
                    scan.status = "completed"
                    scan.completed_at = datetime.utcnow()
                    scan.devices_found = len(devices)
                    scan.open_ports_found = sum(len(d.ports) for d in devices)
                    await session.commit()

            return {
                "scan_id": scan_id,
                "status": "completed",
                "devices_found": len(devices),
            }

        except Exception as e:
            logger.error(f"Scan {scan_id} failed: {e}")
            async with async_session() as session:
                result = await session.execute(
                    select(Scan).where(Scan.id == uuid.UUID(scan_id))
                )
                scan = result.scalar_one_or_none()
                if scan:
                    scan.status = "failed"
                    scan.error_message = str(e)
                    scan.completed_at = datetime.utcnow()
                    await session.commit()
            raise

    return run_async(_run())
