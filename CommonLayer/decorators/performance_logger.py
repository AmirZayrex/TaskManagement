import time
from functools import wraps
from sqlalchemy.orm import Session
from DataAccessLayer.models.performance_log import PerformanceLog
def performance_logger(func):
    """Decorator برای ذخیره زمان اجرای متد در دیتابیس"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000

        session: Session = getattr(args[0], "session", None) or kwargs.get("session")

        if session:
            try:
                log_entry = PerformanceLog(
                    method_name=f"{func.__qualname__}",
                    elapsed_time_ms=elapsed_ms
                )
                session.add(log_entry)
                session.commit()
            except Exception as e:
                print(f"⚠️ Performance log failed: {e}")

        return result

    return wrapper