class DomainError(Exception):
    def __init__(self, message, status=400, code='invalid_request', details=None):
        self.message, self.status, self.code, self.details = message, status, code, details
        super().__init__(message)
