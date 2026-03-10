from enum import Enum


class AppStatus(str, Enum):
    ACTIVE = "ACTIVE"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"


class PolicyStatus(str, Enum):
    ACTIVE = "ACTIVE"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


class SinisterStatus(str, Enum):
    OPEN = "OPEN"
    PENDING = "PENDING"
    SENT = "SENT"
    CLOSED = "CLOSED"
    PAID = "PAID"


class SinisterType(str, Enum):
    PO = "PO"
    SO = "SO"


class ActionTypes(str, Enum):
    REOPEN = "REOPEN"
    CLOSED = "CLOSED"


class AnswerTypes(str, Enum):
    NORMAL = "NORMAL"
    DES = "DES"
    SUB = "SUB"
    OPTIONAL = "OPTIONAL"
    SELECTOR = "SELECTOR"
    OPTIONALNORMAL = "OPTIONALNORMAL"
    MULTIPLE = "MULTIPLE"
    SUBOPTIONAL = "SUBOPTIONAL"
    SELECTOREXCEL = "SELECTOREXCEL"
    SELECTORNORMAL = "SELECTORNORMAL"
    TABLE = "TABLE"


class AuditAction(str, Enum):
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"


class UserRole(str, Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    REGISTER_USER = "REGISTER_USER"
    VIEW_USER = "VIEW_USER"
    SINISTER_REGISTER_USER = "SINISTER_REGISTER_USER"
    PROVIDER_USER = "PROVIDER_USER"
