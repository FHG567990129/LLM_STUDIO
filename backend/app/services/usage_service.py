from sqlalchemy.orm import Session

from app.db.models import UsageLog

def record_usage(
    db: Session,
    user_id: int,
    provider: str,
    model: str,
    status: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    total_tokens: int | None = None,
    latency_ms: float | None = None,
    error_type: str | None = None,
):

    usage = UsageLog(
        user_id=user_id,
        provider=provider,
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        latency_ms=latency_ms,
        status=status,
        error_type=error_type,
    )

    db.add(usage)
    db.commit()
    db.refresh(usage)

    return usage

def get_user_usage(
    db: Session,
    user_id: int,
):
    
    return ( db.query(UsageLog)
    .filter(UsageLog.user_id == user_id)
    .order_by(UsageLog.created_at.desc())
    .all()
    )