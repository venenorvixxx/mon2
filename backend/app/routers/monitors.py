from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Monitor
from app.schemas import (
    MonitorCreate,
    MonitorUpdate,
    MonitorResponse,
    MonitorStats,
)
from app.services.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/monitors", tags=["monitors"])


@router.get("/", response_model=list[MonitorResponse])
def list_monitors(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """List all monitors."""
    query = db.query(Monitor)
    # Если зашел не superadmin, показываем только его собственные мониторы
    if current_user.username != "superadmin":
        query = query.filter(Monitor.user_id == current_user.id)
    return query.order_by(Monitor.created_at.desc()).all()


@router.get("/stats", response_model=MonitorStats)
def get_monitor_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get aggregate monitoring statistics."""
    is_super = current_user.username == "superadmin"

    # Базовые запросы для статистики
    q_total = db.query(func.count(Monitor.id))
    q_up = db.query(func.count(Monitor.id)).where(Monitor.is_enabled == True, Monitor.is_up == True)
    q_down = db.query(func.count(Monitor.id)).where(Monitor.is_enabled == True, Monitor.is_up == False)
    q_disabled = db.query(func.count(Monitor.id)).where(Monitor.is_enabled == False)
    q_avg = db.query(func.avg(Monitor.last_response_time_ms)).where(Monitor.last_response_time_ms.isnot(None))

    # Если зашел обычный пользователь, фильтруем статистику по его user_id
    if not is_super:
        q_total = q_total.filter(Monitor.user_id == current_user.id)
        q_up = q_up.where(Monitor.user_id == current_user.id)
        q_down = q_down.where(Monitor.user_id == current_user.id)
        q_disabled = q_disabled.where(Monitor.user_id == current_user.id)
        q_avg = q_avg.where(Monitor.user_id == current_user.id)

    total = q_total.scalar() or 0
    monitors_up = q_up.scalar() or 0
    monitors_down = q_down.scalar() or 0
    monitors_disabled = q_disabled.scalar() or 0
    avg_resp = q_avg.scalar()

    return MonitorStats(
        total_monitors=total,
        monitors_up=monitors_up,
        monitors_down=monitors_down,
        monitors_disabled=monitors_disabled,
        avg_response_time_ms=round(avg_resp, 2) if avg_resp else None,
    )


@router.post("/", response_model=MonitorResponse, status_code=201)
def create_monitor(data: MonitorCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a new monitor."""
    monitor = Monitor(user_id=current_user.id, **data.model_dump())
    db.add(monitor)
    db.commit()
    db.refresh(monitor)
    return monitor


@router.get("/{monitor_id}", response_model=MonitorResponse)
def get_monitor(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a monitor by ID."""
    monitor = db.get(Monitor, monitor_id)
    # Защита: доступ разрешен только владельцу или пользователю superadmin
    if not monitor or (monitor.user_id != current_user.id and current_user.username != "superadmin"):
        raise HTTPException(status_code=404, detail="Monitor not found")
    return monitor


@router.put("/{monitor_id}", response_model=MonitorResponse)
def update_monitor(monitor_id: int, data: MonitorUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update a monitor."""
    monitor = db.get(Monitor, monitor_id)
    # Защита: изменять может только владелец или пользователь superadmin
    if not monitor or (monitor.user_id != current_user.id and current_user.username != "superadmin"):
        raise HTTPException(status_code=404, detail="Monitor not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(monitor, key, value)

    db.commit()
    db.refresh(monitor)
    return monitor


@router.delete("/{monitor_id}", status_code=204)
def delete_monitor(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Delete a monitor."""
    monitor = db.get(Monitor, monitor_id)
    # Защита: удалять может только владелец или пользователь superadmin
    if not monitor or (monitor.user_id != current_user.id and current_user.username != "superadmin"):
        raise HTTPException(status_code=404, detail="Monitor not found")

    db.delete(monitor)
    db.commit()


@router.post("/{monitor_id}/check", response_model=MonitorResponse)
def trigger_manual_check(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Manually trigger a check for a monitor."""
    from app.services.monitoring import check_monitor_with_alerts

    monitor = db.get(Monitor, monitor_id)
    # Защита: запускать ручную проверку может только владелец или пользователь superadmin
    if not monitor or (monitor.user_id != current_user.id and current_user.username != "superadmin"):
        raise HTTPException(status_code=404, detail="Monitor not found")

    import asyncio
    asyncio.create_task(check_monitor_with_alerts(db, monitor))

    db.refresh(monitor)
    return monitor
