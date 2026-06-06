import os
import pytest
from b2b_pipeline.db import initialize_database, add_lead, get_recipient_emails, get_connection

TEST_DB_PATH = 'test_leads.db'

@pytest.fixture
def setup_database():
    # Setup
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    initialize_database(TEST_DB_PATH)

    yield TEST_DB_PATH

    # Teardown
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

def test_database_initialization(setup_database):
    db_path = setup_database
    conn = get_connection(db_path)
    cursor = conn.cursor()

    # Check if table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='leads'")
    table = cursor.fetchone()
    assert table is not None
    assert table[0] == 'leads'

    conn.close()

def test_add_lead_and_get_emails(setup_database):
    db_path = setup_database

    # Add leads
    add_lead(
        company_name="Acme Corp",
        email="contact@acme.com",
        website_url="https://acme.com",
        phone="123-456-7890",
        db_path=db_path
    )

    add_lead(
        company_name="Globex",
        email="info@globex.com",
        db_path=db_path
    )

    # Retrieve emails
    emails = get_recipient_emails(db_path=db_path)

    assert len(emails) == 2
    assert "contact@acme.com" in emails
    assert "info@globex.com" in emails

def test_default_lead_status(setup_database):
    db_path = setup_database

    lead_id = add_lead(
        company_name="Test Corp",
        email="test@testcorp.com",
        db_path=db_path
    )

    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT lead_status FROM leads WHERE id=?", (lead_id,))
    status = cursor.fetchone()[0]
    conn.close()

    assert status == 'Pending Review'
