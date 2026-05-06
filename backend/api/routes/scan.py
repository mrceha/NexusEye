# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Scan Management API Routes
"""
from datetime import datetime
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.database import get_db, Scan, ScanStatus, ScanType, User
from backend.models.schemas import ScanCreate, ScanResponse, ScanProgress
from backend.api.routes.auth import get_current_user
from backend.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/scans", tags=["Scans"])


@router.post("", response_model=ScanResponse, status_code=201)
async def create_scan(
    data: ScanCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a new scan job."""
    scan = Scan(
        user_id=user.id,
        name=data.name or f"Scan {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
        targets=data.targets,
        ports=data.ports,
        scan_type=ScanType(data.scan_type),
        status=ScanStatus.PENDING,
    )
    db.add(scan)
    await db.flush()
    await db.refresh(scan)

    # Queue Celery task
    try:
        from backend.workers.tasks import execute_scan
        task = execute_scan.delay(
            scan_id=str(scan.id),
            targets=data.targets,
            ports=data.ports,
            scan_type=data.scan_type,
            user_id=str(user.id),
        )
        scan.celery_task_id = task.id
        await db.flush()
    except Exception as e:
        scan.status = ScanStatus.FAILED
        scan.error_message = f"Failed to queue scan: {e}"
        await db.flush()

    return ScanResponse.model_validate(scan)


@router.get("", response_model=list[ScanResponse])
async def list_scans(
    status: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user's scans."""
    query = select(Scan).where(Scan.user_id == user.id)
    if status:
        query = query.where(Scan.status == status)
    query = query.order_by(desc(Scan.created_at)).offset(offset).limit(limit)

    result = await db.execute(query)
    scans = result.scalars().all()
    return [ScanResponse.model_validate(s) for s in scans]


@router.get("/{scan_id}", response_model=ScanResponse)
async def get_scan(
    scan_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get scan details."""
    result = await db.execute(
        select(Scan).where(Scan.id == scan_id, Scan.user_id == user.id)
    )
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return ScanResponse.model_validate(scan)


@router.get("/{scan_id}/progress", response_model=ScanProgress)
async def get_scan_progress(
    scan_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get real-time scan progress."""
    result = await db.execute(
        select(Scan).where(Scan.id == scan_id, Scan.user_id == user.id)
    )
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    total = scan.total_hosts or 1
    progress = (scan.scanned_hosts / total * 100) if total > 0 else 0

    return ScanProgress(
        scan_id=scan.id,
        status=scan.status.value if hasattr(scan.status, 'value') else scan.status,
        scanned_hosts=scan.scanned_hosts,
        total_hosts=scan.total_hosts,
        open_ports_found=scan.open_ports_found,
        devices_found=scan.devices_found,
        progress_percent=round(progress, 1),
    )


@router.delete("/{scan_id}", status_code=204)
async def cancel_scan(
    scan_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel a running scan."""
    result = await db.execute(
        select(Scan).where(Scan.id == scan_id, Scan.user_id == user.id)
    )
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    if scan.celery_task_id:
        try:
            from backend.workers.celery_app import celery_app
            celery_app.control.revoke(scan.celery_task_id, terminate=True)
        except Exception:
            pass

    scan.status = ScanStatus.CANCELLED
    scan.completed_at = datetime.utcnow()
    await db.flush()
