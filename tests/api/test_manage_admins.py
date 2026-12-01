from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.routes.api_routes import manage_admins


class FakeQuery:
    def __init__(self, user):
        self.user = user

    def filter(self, *_args):
        return self

    def first(self):
        return self.user


class FakeDatabase:
    def __init__(self, user):
        self.user = user
        self.deleted = False
        self.committed = False

    def query(self, _model):
        return FakeQuery(self.user)

    def delete(self, _user):
        self.deleted = True

    def commit(self):
        self.committed = True

    def rollback(self):
        pass


def test_delete_default_admin_is_forbidden(monkeypatch):
    monkeypatch.setattr(manage_admins, "default_admin_username", "admin")
    db = FakeDatabase(SimpleNamespace(username="admin"))

    with pytest.raises(HTTPException) as exc_info:
        manage_admins.delete_user(
            "admin",
            db=db,
            current_user=SimpleNamespace(username="admin"),
        )

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Default user can't be deleted"
    assert not db.deleted
    assert not db.committed
