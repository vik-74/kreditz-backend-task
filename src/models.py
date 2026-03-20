from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.db import Base


class IngestionFile(Base):
    __tablename__ = "ingestion_files"

    id = Column(Integer, primary_key=True)
    source_file_name = Column(String, nullable=False)
    ingested_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # One imported file can contain many accounts.
    accounts = relationship("Account", back_populates="ingestion_file")


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True)
    ingestion_file_id = Column(Integer, ForeignKey("ingestion_files.id"), nullable=False)

    # External account identifier from the source JSON.
    uid = Column(String, nullable=False)
    holder_name = Column(String, nullable=True)
    details = Column(String, nullable=True)
    product = Column(String, nullable=True)
    currency = Column(String, nullable=True)
    iban = Column(String, nullable=True)
    bban = Column(String, nullable=True)
    identification_hash = Column(String, nullable=True)
    bic_fi = Column(String, nullable=True)
    cash_account_type = Column(String, nullable=True)

    ingestion_file = relationship("IngestionFile", back_populates="accounts")
    balances = relationship("Balance", back_populates="account", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="account", cascade="all, delete-orphan")

    # A file should not contain the same account twice.
    __table_args__ = (
        UniqueConstraint("ingestion_file_id", "uid", name="uq_accounts_file_uid"),
        Index("ix_accounts_uid", "uid"),
    )


class Balance(Base):
    __tablename__ = "balances"

    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)

    balance_name = Column(String, nullable=True)
    balance_type = Column(String, nullable=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, nullable=False)
    reference_date = Column(Date, nullable=True)
    last_change_date_time = Column(String, nullable=True)
    last_committed_transaction = Column(String, nullable=True)

    account = relationship("Account", back_populates="balances")

    __table_args__ = (
        Index("ix_balances_account_id", "account_id"),
        Index("ix_balances_reference_date", "reference_date"),
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)

    # External transaction reference from the source file.
    external_transaction_id = Column(String, nullable=True)

    # Original account identifier from the source transaction payload.
    bank_account_id = Column(String, nullable=True)

    booking_date = Column(Date, nullable=True)
    value_date = Column(Date, nullable=True)
    transaction_date = Column(Date, nullable=True)

    # Amount is stored as a signed number:
    # CRDT -> positive
    # DBIT -> negative
    amount = Column(Float, nullable=False, default=0.0)
    currency = Column(String, nullable=True)
    credit_debit_indicator = Column(String, nullable=True)

    # Human-readable transaction description.
    description = Column(Text, nullable=True)
    raw_status = Column(String, nullable=True)

    # Processing output fields.
    category = Column(String, nullable=True)
    is_anomaly = Column(Boolean, nullable=False, default=False)
    anomaly_reason = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    account = relationship("Account", back_populates="transactions")

    __table_args__ = (
        # Prevent duplicate inserts for the same source transaction on the same account.
        UniqueConstraint("account_id", "external_transaction_id", name="uq_transactions_account_external_id"),
        Index("ix_transactions_account_id", "account_id"),
        Index("ix_transactions_booking_date", "booking_date"),
        Index("ix_transactions_category", "category"),
        Index("ix_transactions_is_anomaly", "is_anomaly"),
        Index("ix_transactions_external_transaction_id", "external_transaction_id"),
    )