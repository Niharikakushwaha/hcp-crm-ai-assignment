import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship

from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(String(36), primary_key=True, default=gen_id)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255), nullable=True)
    hospital = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp", cascade="all, delete-orphan")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(String(36), primary_key=True, default=gen_id)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=False)
    interaction_type = Column(String(50), default="Meeting")
    date = Column(String(20), nullable=False)
    time = Column(String(20), nullable=False)
    attendees = Column(Text, nullable=True)  # comma separated
    topics_discussed = Column(Text, nullable=True)
    materials_shared = Column(Text, nullable=True)  # comma separated material names
    samples_distributed = Column(Text, nullable=True)  # comma separated sample names
    sentiment = Column(Enum("Positive", "Neutral", "Negative", name="sentiment_enum"), default="Neutral")
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    source = Column(String(20), default="form")  # "form" or "chat"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")


class FollowUp(Base):
    __tablename__ = "follow_ups"

    id = Column(String(36), primary_key=True, default=gen_id)
    interaction_id = Column(String(36), ForeignKey("interactions.id"), nullable=True)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=True)
    description = Column(Text, nullable=False)
    due_date = Column(String(20), nullable=True)
    status = Column(String(20), default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)
