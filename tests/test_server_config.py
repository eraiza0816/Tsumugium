import pytest


class TestServerConfig:
  """ServerConfig: get/set/reset/get_all と新カラム AutoUpdate/AutoUpdateCheck の動作"""

  def test_init_creates_table(self, server_config):
    info = server_config._conn.execute("PRAGMA table_info(guild_config)").fetchall()
    cols = {c[1] for c in info}
    expected = {
      "guild_id", "TextTarget", "VoiceTarget", "Speaker", "Volume",
      "Speed", "MaxChar", "AutoJoin", "AccessNotice", "Language",
      "Greeting", "AutoUpdate", "AutoUpdateCheck",
    }
    assert expected.issubset(cols), f"Missing columns: {expected - cols}"

  def test_defaults_returned_for_new_guild(self, server_config, sample_guild_id):
    assert server_config.get(sample_guild_id, "Volume") == 100
    assert server_config.get(sample_guild_id, "Speaker") is None
    assert server_config.get(sample_guild_id, "AutoJoin") is False
    assert server_config.get(sample_guild_id, "AutoUpdate") is False
    assert server_config.get(sample_guild_id, "AutoUpdateCheck") is True
    assert server_config.get(sample_guild_id, "Language") == "ja"

  def test_set_and_get_values(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Volume", 75)
    assert server_config.get(sample_guild_id, "Volume") == 75

    server_config.set(sample_guild_id, "AutoJoin", True)
    assert server_config.get(sample_guild_id, "AutoJoin") is True

    server_config.set(sample_guild_id, "AutoUpdate", True)
    assert server_config.get(sample_guild_id, "AutoUpdate") is True

    server_config.set(sample_guild_id, "AutoUpdateCheck", False)
    assert server_config.get(sample_guild_id, "AutoUpdateCheck") is False

    server_config.set(sample_guild_id, "Language", "en")
    assert server_config.get(sample_guild_id, "Language") == "en"

  def test_set_raises_on_invalid_value(self, server_config, sample_guild_id):
    with pytest.raises(ValueError):
      server_config.set(sample_guild_id, "Volume", 999)
    with pytest.raises(ValueError):
      server_config.set(sample_guild_id, "Language", "invalid_lang")
    with pytest.raises(ValueError):
      server_config.set(sample_guild_id, "AutoJoin", "not_bool")

  def test_set_raises_on_unknown_key(self, server_config, sample_guild_id):
    with pytest.raises(KeyError):
      server_config.set(sample_guild_id, "NonExistent", 42)

  def test_reset_to_default(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Volume", 50)
    assert server_config.get(sample_guild_id, "Volume") == 50
    server_config.reset(sample_guild_id, "Volume")
    assert server_config.get(sample_guild_id, "Volume") == 100

  def test_get_all_returns_all_keys(self, server_config, sample_guild_id):
    all_vals = server_config.get_all(sample_guild_id)
    expected_keys = {
      "TextTarget", "VoiceTarget", "Speaker", "Volume", "Speed",
      "MaxChar", "AutoJoin", "AccessNotice", "Language", "Greeting",
      "AutoUpdate", "AutoUpdateCheck",
    }
    assert set(all_vals.keys()) == expected_keys
    assert all_vals["AutoUpdate"] is False
    assert all_vals["AutoUpdateCheck"] is True

  def test_get_raw_speaker_returns_none_for_default(self, server_config, sample_guild_id):
    assert server_config.get_raw_speaker(sample_guild_id) is None

  def test_get_raw_speaker_after_set(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Speaker", 3)
    assert server_config.get_raw_speaker(sample_guild_id) == 3
    assert server_config.get(sample_guild_id, "Speaker") == 3

  def test_speaker_default_is_none(self, server_config, sample_guild_id):
    s = server_config.get(sample_guild_id, "Speaker")
    assert s is None

  def test_remove_guild(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Volume", 50)
    server_config.remove_guild(sample_guild_id)
    all_vals = server_config.get_all(sample_guild_id)
    assert all_vals["Volume"] == 100

  def test_get_all_guild_ids(self, server_config, sample_guild_id):
    sid2 = 9999999999
    assert server_config.get_all_guild_ids() == set()
    server_config.init_guild(sample_guild_id)
    server_config.init_guild(sid2)
    ids = server_config.get_all_guild_ids()
    assert str(sample_guild_id) in ids
    assert str(sid2) in ids

  def test_volume_to_vvtts(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Volume", 50)
    assert server_config.volume_to_vvtts(sample_guild_id) == 0.5

  def test_speed_to_vvtts(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Speed", 150)
    assert server_config.speed_to_vvtts(sample_guild_id) == 1.5

  def test_init_guild_does_not_overwrite(self, server_config, sample_guild_id):
    server_config.set(sample_guild_id, "Volume", 42)
    server_config.init_guild(sample_guild_id)
    assert server_config.get(sample_guild_id, "Volume") == 42

  def test_autoupdate_column_migration_idempotent(self, server_config, temp_db):
    from server_config import ServerConfig
    sc1 = ServerConfig(temp_db)
    sc1.init_guild(1)
    sc1.set(1, "AutoUpdate", True)
    sc2 = ServerConfig(temp_db)
    assert sc2.get(1, "AutoUpdate") is True
    assert sc2.get(1, "AutoUpdateCheck") is True
