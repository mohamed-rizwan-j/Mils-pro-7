import pytest
from src.sql_chain import check_sql

def test_select_allowed(): check_sql("SELECT SUM(total_amount) FROM orders WHERE status != 'cancelled'")
@pytest.mark.parametrize("query",["DELETE FROM orders","SELECT 1; DROP TABLE orders","PRAGMA table_info(orders)","UPDATE orders SET status='x'"])
def test_write_or_admin_sql_rejected(query):
    with pytest.raises(ValueError): check_sql(query)
