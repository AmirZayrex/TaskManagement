import inspect
from functools import wraps
from typing import get_type_hints

def enforce_types(func):
    """
    Decorator برای بررسی انطباق ورودی‌ها و خروجی‌ها با تایپ‌هینت‌ها.
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        # گرفتن تایپ‌هینت‌ها
        hints = get_type_hints(func)
        sig = inspect.signature(func)
        bound_args = sig.bind(*args, **kwargs)
        bound_args.apply_defaults()

        # بررسی ورودی‌ها
        for name, value in bound_args.arguments.items():
            if name in hints:
                expected_type = hints[name]
                if not isinstance(value, expected_type) and value is not None:
                    raise TypeError(
                        f"Argument '{name}' must be {expected_type}, got {type(value)}"
                    )

        # اجرای تابع اصلی
        result = func(*args, **kwargs)

        # بررسی خروجی
        if "return" in hints:
            expected_return_type = hints["return"]
            if not isinstance(result, expected_return_type) and result is not None:
                raise TypeError(
                    f"Return value must be {expected_return_type}, got {type(result)}"
                )

        return result

    return wrapper