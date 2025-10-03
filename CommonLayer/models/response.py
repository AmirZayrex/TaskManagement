from typing import Optional

class Response:
    def __init__(self, success: bool, message: Optional[str] = None, data = None):
        self.success = success
        self.message = message
        self.data = data