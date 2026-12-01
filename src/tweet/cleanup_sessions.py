from datetime import datetime, timezone

from sqlalchemy import delete, or_
from sqlalchemy.exc import SQLAlchemyError

from tweet.database import SessionLocal
from tweet.models.session import UserSession

def cleanupSessions():
    db = SessionLocal()

    try:
        result = db.execute(delete(UserSession).where(
            or_(
                UserSession.expires_at <= datetime.now(timezone.utc),
                UserSession.is_revoked.is_(True)
            )
        ))

        deleted_count = result.rowcount

        db.commit()

        print(f"Cleanup successful. Deleted {deleted_count} sessions.")

    except SQLAlchemyError as exc:
        db.rollback()
        print(f"Session cleanup failed: {exc}")
    finally:
        db.close()



if __name__ == "__main__":
    cleanupSessions()



