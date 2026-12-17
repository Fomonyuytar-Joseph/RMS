from enum import Enum


class RoleName(str, Enum):
    LECTURER = "LECTURER"
    HOD = "HOD"
    DEAN = "DEAN"
    SUPPORT_STAFF = "SUPPORT_STAFF"
    ADMIN = "ADMIN"


class ScopeType(str, Enum):
    DEPARTMENT = "DEPARTMENT"  # scope_id = the department
    FACULTY = "FACULTY"        # scope_id is empty: the whole faculty


def in_list(column: str, enum_cls: type[Enum]) -> str:
    values = ", ".join(f"'{m.value}'" for m in enum_cls)
    return f"{column} IN ({values})"
