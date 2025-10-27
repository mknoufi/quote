"""
Database Layer Tests
Comprehensive tests for database operations, models, and repositories
"""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, Mock

from core.database import (
    DatabaseManager, QuotationRepository, Quotation, QuotationStatus,
    DatabaseError, TransactionError
)


class TestQuotation:
    """Test Quotation model"""

    def test_quotation_creation(self):
        """Test quotation creation with valid data"""
        quotation = Quotation(
            qtn_no="QTN-001",
            qtn_date="2024-01-15",
            customer_name="Test Customer",
            grand_total=1000.0
        )

        assert quotation.qtn_no == "QTN-001"
        assert quotation.customer_name == "Test Customer"
        assert quotation.grand_total == 1000.0
        assert quotation.status == QuotationStatus.DRAFT

    def test_quotation_validation(self):
        """Test quotation validation rules"""
        # Test empty quotation number
        with pytest.raises(ValueError, match="Quotation number is required"):
            Quotation(qtn_no="", customer_name="Test")

        # Test negative grand total
        with pytest.raises(ValueError, match="Grand total cannot be negative"):
            Quotation(qtn_no="QTN-001", grand_total=-100.0)

        # Test invalid tax percentage
        with pytest.raises(ValueError, match="Tax percentage must be between 0 and 100"):
            Quotation(qtn_no="QTN-001", tax_pct=150.0)

    def test_quotation_to_dict(self):
        """Test quotation to dictionary conversion"""
        quotation = Quotation(
            qtn_no="QTN-001",
            qtn_date="2024-01-15",
            customer_name="Test Customer",
            grand_total=1000.0,
            status=QuotationStatus.SENT
        )

        data = quotation.to_dict()

        assert data['qtn_no'] == "QTN-001"
        assert data['customer_name'] == "Test Customer"
        assert data['status'] == "Sent"

    def test_quotation_from_dict(self):
        """Test quotation creation from dictionary"""
        data = {
            'qtn_no': 'QTN-001',
            'qtn_date': '2024-01-15',
            'customer_name': 'Test Customer',
            'grand_total': 1000.0,
            'status': 'Sent',
            'created_at': '2024-01-15T10:00:00',
            'updated_at': '2024-01-15T11:00:00'
        }

        quotation = Quotation.from_dict(data)

        assert quotation.qtn_no == "QTN-001"
        assert quotation.status == QuotationStatus.SENT
        assert isinstance(quotation.created_at, datetime)


class TestDatabaseManager:
    """Test DatabaseManager"""

    def test_database_manager_initialization(self, temp_db):
        """Test database manager initialization"""
        with patch('core.database.DatabaseManager') as mock_manager:
            mock_manager.return_value.db_path = temp_db
            manager = DatabaseManager()
            assert manager.db_path == temp_db

    def test_create_tables(self, temp_db):
        """Test table creation"""
        with patch('core.database.DatabaseManager') as mock_manager:
            mock_manager.return_value.db_path = temp_db
            manager = DatabaseManager()

            # Verify tables are created
            with manager.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
                tables = [row[0] for row in cursor.fetchall()]

                assert 'quotations' in tables
                assert 'customers' in tables
                assert 'templates' in tables
                assert 'migrations' in tables


class TestQuotationRepository:
    """Test QuotationRepository"""

    @pytest.fixture
    def repository(self, test_database_manager):
        """Create repository for testing"""
        return QuotationRepository(test_database_manager)

    def test_create_quotation(self, repository, sample_quotation):
        """Test quotation creation"""
        created_quotation = repository.create(sample_quotation)

        assert created_quotation.id is not None
        assert created_quotation.qtn_no == sample_quotation.qtn_no
        assert created_quotation.customer_name == sample_quotation.customer_name

    def test_get_quotation_by_id(self, repository, sample_quotation):
        """Test getting quotation by ID"""
        # Create quotation first
        created_quotation = repository.create(sample_quotation)

        # Retrieve quotation
        retrieved_quotation = repository.get_by_id(created_quotation.id)

        assert retrieved_quotation is not None
        assert retrieved_quotation.qtn_no == sample_quotation.qtn_no
        assert retrieved_quotation.customer_name == sample_quotation.customer_name

    def test_get_quotation_by_qtn_no(self, repository, sample_quotation):
        """Test getting quotation by quotation number"""
        # Create quotation first
        created_quotation = repository.create(sample_quotation)

        # Retrieve quotation
        retrieved_quotation = repository.get_by_qtn_no(sample_quotation.qtn_no)

        assert retrieved_quotation is not None
        assert retrieved_quotation.id == created_quotation.id
        assert retrieved_quotation.qtn_no == sample_quotation.qtn_no

    def test_update_quotation(self, repository, sample_quotation):
        """Test quotation update"""
        # Create quotation first
        created_quotation = repository.create(sample_quotation)

        # Update quotation
        created_quotation.customer_name = "Updated Customer"
        created_quotation.grand_total = 2000.0
        updated_quotation = repository.update(created_quotation)

        # Verify update
        retrieved_quotation = repository.get_by_id(created_quotation.id)
        assert retrieved_quotation.customer_name == "Updated Customer"
        assert retrieved_quotation.grand_total == 2000.0

    def test_delete_quotation(self, repository, sample_quotation):
        """Test quotation deletion (soft delete)"""
        # Create quotation first
        created_quotation = repository.create(sample_quotation)

        # Delete quotation
        result = repository.delete(created_quotation.id)
        assert result is True

        # Verify quotation is soft deleted
        retrieved_quotation = repository.get_by_id(created_quotation.id)
        assert retrieved_quotation is None

    def test_list_quotations(self, repository, test_quotations_data):
        """Test listing quotations with pagination"""
        # Create test quotations
        for data in test_quotations_data:
            quotation = Quotation(
                qtn_no=data['qtn_no'],
                qtn_date=data['qtn_date'],
                customer_name=data['customer_name'],
                grand_total=data['grand_total'],
                status=QuotationStatus(data['status'])
            )
            repository.create(quotation)

        # List quotations
        quotations = repository.list_all(limit=10, offset=0)

        assert len(quotations) == 3
        assert quotations[0].qtn_no == "QTN-003"  # Most recent first

    def test_search_quotations(self, repository, sample_quotation):
        """Test quotation search"""
        # Create quotation
        repository.create(sample_quotation)

        # Search by customer name
        results = repository.search("Test Customer")
        assert len(results) == 1
        assert results[0].customer_name == "Test Customer"

        # Search by quotation number
        results = repository.search("QTN-001")
        assert len(results) == 1
        assert results[0].qtn_no == "QTN-001"

    def test_list_quotations_by_status(self, repository, test_quotations_data):
        """Test listing quotations by status"""
        # Create test quotations
        for data in test_quotations_data:
            quotation = Quotation(
                qtn_no=data['qtn_no'],
                qtn_date=data['qtn_date'],
                customer_name=data['customer_name'],
                grand_total=data['grand_total'],
                status=QuotationStatus(data['status'])
            )
            repository.create(quotation)

        # List only draft quotations
        draft_quotations = repository.list_all(status=QuotationStatus.DRAFT)
        assert len(draft_quotations) == 1
        assert draft_quotations[0].status == QuotationStatus.DRAFT

        # List only sent quotations
        sent_quotations = repository.list_all(status=QuotationStatus.SENT)
        assert len(sent_quotations) == 1
        assert sent_quotations[0].status == QuotationStatus.SENT


class TestDatabaseErrors:
    """Test database error handling"""

    def test_database_error_creation(self):
        """Test database error creation"""
        error = DatabaseError("Test error message")
        assert str(error) == "Test error message"

    def test_transaction_error_creation(self):
        """Test transaction error creation"""
        error = TransactionError("Transaction failed")
        assert str(error) == "Transaction failed"

    def test_quotation_repository_error_handling(self, test_database_manager):
        """Test repository error handling"""
        repository = QuotationRepository(test_database_manager)

        # Test with invalid quotation data
        invalid_quotation = Quotation(
            qtn_no="",  # Invalid empty quotation number
            customer_name="Test"
        )

        with pytest.raises(ValueError):
            repository.create(invalid_quotation)


class TestDatabaseMigrations:
    """Test database migrations"""

    def test_migration_application(self, temp_db):
        """Test migration application"""
        with patch('core.database.DatabaseManager') as mock_manager:
            mock_manager.return_value.db_path = temp_db
            manager = DatabaseManager()

            # Verify migrations table exists
            with manager.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='migrations'"
                )
                assert cursor.fetchone() is not None

    def test_migration_version_tracking(self, temp_db):
        """Test migration version tracking"""
        with patch('core.database.DatabaseManager') as mock_manager:
            mock_manager.return_value.db_path = temp_db
            manager = DatabaseManager()

            # Check migration records
            with manager.get_connection() as conn:
                cursor = conn.execute("SELECT version, name FROM migrations")
                migrations = cursor.fetchall()

                assert len(migrations) > 0
                assert all(migration[0] > 0 for migration in migrations)


class TestDatabasePerformance:
    """Test database performance"""

    @pytest.mark.slow
    def test_bulk_quotation_creation(self, repository):
        """Test bulk quotation creation performance"""
        quotations = []

        # Create 100 quotations
        for i in range(100):
            quotation = Quotation(
                qtn_no=f"QTN-{i:03d}",
                qtn_date="2024-01-15",
                customer_name=f"Customer {i}",
                grand_total=1000.0 + i
            )
            quotations.append(quotation)

        # Measure creation time
        import time
        start_time = time.time()

        for quotation in quotations:
            repository.create(quotation)

        end_time = time.time()
        creation_time = end_time - start_time

        # Should complete within reasonable time (adjust threshold as needed)
        assert creation_time < 5.0  # 5 seconds for 100 quotations

    @pytest.mark.slow
    def test_large_dataset_search(self, repository):
        """Test search performance with large dataset"""
        # Create 1000 quotations
        for i in range(1000):
            quotation = Quotation(
                qtn_no=f"QTN-{i:04d}",
                qtn_date="2024-01-15",
                customer_name=f"Customer {i % 100}",  # 100 unique customers
                grand_total=1000.0 + i
            )
            repository.create(quotation)

        # Measure search time
        import time
        start_time = time.time()

        results = repository.search("Customer 50")

        end_time = time.time()
        search_time = end_time - start_time

        # Should find results quickly
        assert search_time < 1.0  # 1 second for search
        assert len(results) > 0
