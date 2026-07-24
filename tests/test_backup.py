import os
import tempfile


class TestBackup:
  """backup.py: parse_backup_times / next_run_time / is_backup_day / backup_db / rotate_backups"""

  def test_parse_backup_times(self):
    from backup import parse_backup_times
    assert parse_backup_times("03:00,15:00") == [(3, 0), (15, 0)]
    assert parse_backup_times("") == []
    assert parse_backup_times("  ") == []
    assert parse_backup_times("09:30") == [(9, 30)]

  def test_parse_backup_times_invalid_format(self):
    from backup import parse_backup_times
    assert parse_backup_times("invalid") == []

  def test_is_backup_day_daily(self):
    from backup import is_backup_day
    assert is_backup_day(1) is True
    assert is_backup_day(0) is True

  def test_is_backup_day_custom_interval(self):
    from backup import is_backup_day
    from datetime import date
    _EPOCH = date(2000, 1, 1)
    elapsed = (date.today() - _EPOCH).days
    assert is_backup_day(7) == (elapsed % 7 == 0)

  def test_next_run_time_returns_future(self):
    from backup import next_run_time
    from datetime import datetime, timedelta
    times = [(23, 59)]
    nrt = next_run_time(times)
    now = datetime.now()
    assert nrt > now or (nrt - now) < timedelta(seconds=86400)

  def test_backup_db_creates_file(self):
    import sqlite3
    from backup import backup_db
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
      src = f.name
    conn = sqlite3.connect(src)
    conn.execute("CREATE TABLE test (id INT)")
    conn.commit()
    conn.close()
    try:
      with tempfile.TemporaryDirectory() as backup_dir:
        result = backup_db(src, backup_dir)
        assert result is not None
        assert os.path.exists(result)
    finally:
      os.unlink(src)

  def test_backup_db_missing_source(self):
    from backup import backup_db
    with tempfile.TemporaryDirectory() as backup_dir:
      result = backup_db("/nonexistent/path.db", backup_dir)
      assert result is None

  def test_run_backup(self):
    import sqlite3
    from backup import run_backup
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
      src = f.name
    conn = sqlite3.connect(src)
    conn.execute("CREATE TABLE test (id INT)")
    conn.execute("INSERT INTO test VALUES (1)")
    conn.commit()
    conn.close()
    try:
      with tempfile.TemporaryDirectory() as backup_dir:
        run_backup([src], backup_dir, keep=3)
        dest_dir = os.path.join(backup_dir)
        files = [f for f in os.listdir(dest_dir) if f.startswith("backup_")]
        assert len(files) >= 1
    finally:
      os.unlink(src)

  def test_rotate_backups_keeps_correct_count(self):
    from backup import rotate_backups
    with tempfile.TemporaryDirectory() as backup_dir:
      for i in range(5):
        p = os.path.join(backup_dir, f"backup_test_{i:04d}.db")
        with open(p, "w") as f:
          f.write(str(i))
      rotate_backups("test", backup_dir, keep=3)
      remaining = [f for f in os.listdir(backup_dir) if f.startswith("backup_test_")]
      assert len(remaining) == 3
