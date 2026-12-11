from datetime import datetime

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.identity.models import Professor, Student
from app.meetings.models import Meeting, MeetingStatus
from app.shared.database import Base
from app.slots.models import Slot


@pytest.fixture
def db():
    local_testing_engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    local_session = sessionmaker(bind=local_testing_engine)
    Base.metadata.create_all(bind=local_testing_engine)
    database = local_session()
    yield database
    database.close()


@pytest.fixture
def sample_data(db):
    professor_test = Professor(
        name="TestProfessor", email="professor@example.com", password_hash="not-used"
    )
    student1_test = Student(
        name="TestStudent1", email="student1@example.com", password_hash="not-used"
    )
    student2_test = Student(
        name="TestStudent2", email="student2@example.com", password_hash="not-used"
    )
    slot = Slot(
        professor=professor_test,
        starts_at=datetime(2026, 10, 1, 0, 0),
        ends_at=datetime(2026, 10, 1, 1, 0),
        location="Office 12",
    )
    db.add_all([professor_test, student1_test, student2_test, slot])
    db.commit()
    return {"slot": slot, "student_1": student1_test, "student_2": student2_test}


def test_second_active_meeting_on_same_slot_is_rejected(db, sample_data):
    meeting_st1 = Meeting(
        slot_id=sample_data["slot"].id,
        student_id=sample_data["student_1"].id,
        reason="Preparing projects",
    )
    db.add(meeting_st1)
    db.commit()
    meeting_st2 = Meeting(
        slot_id=sample_data["slot"].id,
        student_id=sample_data["student_2"].id,
        reason="Preparing examns",
    )
    db.add(meeting_st2)
    with pytest.raises(IntegrityError, match="UNIQUE constraint failed"):
        db.commit()


def test_new_request_is_allowed_after_decline(db, sample_data):
    meeting_st1_declined = Meeting(
        slot_id=sample_data["slot"].id,
        student_id=sample_data["student_1"].id,
        status=MeetingStatus.DECLINED,
        reason="very good reason",
    )
    db.add(meeting_st1_declined)
    db.commit()
    meeting_st2 = Meeting(
        slot_id=sample_data["slot"].id,
        student_id=sample_data["student_2"].id,
        reason="Preparing projects",
    )
    db.add(meeting_st2)
    db.commit()
    num_meetings = len(db.scalars(select(Meeting)).all())
    assert num_meetings == 2, f"Expected at least 2 meetings but found {num_meetings!r}"


def test_meeting_with_unknown_student_is_rejected(db, sample_data):
    meeting_unexisting_student = Meeting(
        slot_id=sample_data["slot"].id,
        student_id=9999,
        reason="very good reason",
    )
    db.add(meeting_unexisting_student)
    with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
        db.commit()
