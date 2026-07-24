import pytest


class TestDictManager:
  """DictManager: 辞書 CRUD と sound_id 管理"""

  def test_add_and_get_entries(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "hello", "こんにちは")
    dict_manager.add(sample_guild_id, "world", "せかい")
    normal, priority = dict_manager.get_entries(sample_guild_id)
    items = dict(normal + priority)
    assert items["hello"] == "こんにちは"
    assert items["world"] == "せかい"

  def test_add_overwrite_returns_true(self, dict_manager, sample_guild_id):
    assert dict_manager.add(sample_guild_id, "test", "てすと") is False
    assert dict_manager.add(sample_guild_id, "test", "テスト") is True

  def test_add_raises_on_too_long(self, dict_manager, sample_guild_id):
    with pytest.raises(ValueError, match="too_long"):
      dict_manager.add(sample_guild_id, "x", "あ" * 51)

  def test_delete_returns_read_and_removes(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "hello", "こんにちは")
    read = dict_manager.delete(sample_guild_id, "hello")
    assert read == "こんにちは"
    normal, priority = dict_manager.get_entries(sample_guild_id)
    assert len(normal) + len(priority) == 0

  def test_delete_not_found_returns_none(self, dict_manager, sample_guild_id):
    assert dict_manager.delete(sample_guild_id, "nonexistent") is None

  def test_add_sound_and_get_sound_entries(self, dict_manager, sample_guild_id):
    dict_manager.add_sound(sample_guild_id, "sound1", "sid_123")
    normal, priority = dict_manager.get_sound_entries(sample_guild_id)
    items = dict((w, sid) for w, sid, _, _ in normal + priority)
    assert items["sound1"] == "sid_123"

  def test_add_sound_overwrite(self, dict_manager, sample_guild_id):
    assert dict_manager.add_sound(sample_guild_id, "s", "sid_1") is False
    assert dict_manager.add_sound(sample_guild_id, "s", "sid_2") is True

  def test_delete_sound_returns_sound_id(self, dict_manager, sample_guild_id):
    dict_manager.add_sound(sample_guild_id, "s", "sid_1")
    sid = dict_manager.delete_sound(sample_guild_id, "s")
    assert sid == "sid_1"
    normal, priority = dict_manager.get_sound_entries(sample_guild_id)
    assert len(normal) + len(priority) == 0

  def test_delete_sound_not_found(self, dict_manager, sample_guild_id):
    assert dict_manager.delete_sound(sample_guild_id, "nonexistent") is None

  def test_delete_with_reading_preserves_row(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "w", "よみ")
    dict_manager.add_sound(sample_guild_id, "w", "sid_1")
    dict_manager.delete_sound(sample_guild_id, "w")
    normal, priority = dict_manager.get_sound_entries(sample_guild_id)
    assert len(normal) + len(priority) == 0
    normal_r, priority_r = dict_manager.get_entries(sample_guild_id)
    assert dict(normal_r + priority_r).get("w") == "よみ"

  def test_delete_with_sound_preserves_row(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "w", "よみ")
    dict_manager.add_sound(sample_guild_id, "w", "sid_1")
    dict_manager.delete(sample_guild_id, "w")
    normal_r, priority_r = dict_manager.get_entries(sample_guild_id)
    assert len(normal_r) + len(priority_r) == 0
    normal_s, priority_s = dict_manager.get_sound_entries(sample_guild_id)
    assert dict((w, sid) for w, sid, _, _ in normal_s + priority_s).get("w") == "sid_1"

  def test_invalidate_sound_deletes_row_if_no_reading(self, dict_manager, sample_guild_id):
    dict_manager.add_sound(sample_guild_id, "w", "sid_1")
    dict_manager.invalidate_sound(sample_guild_id, "sid_1")
    normal, priority = dict_manager.get_sound_entries(sample_guild_id)
    assert len(normal) + len(priority) == 0

  def test_invalidate_sound_nullifies_if_reading_exists(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "w", "よみ")
    dict_manager.add_sound(sample_guild_id, "w", "sid_1")
    dict_manager.invalidate_sound(sample_guild_id, "sid_1")
    normal_s, priority_s = dict_manager.get_sound_entries(sample_guild_id)
    assert len(normal_s) + len(priority_s) == 0
    normal_r, priority_r = dict_manager.get_entries(sample_guild_id)
    assert dict(normal_r + priority_r).get("w") == "よみ"

  def test_delete_entry_removes_row_completely(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "w", "よみ")
    dict_manager.add_sound(sample_guild_id, "w", "sid_1")
    dict_manager.delete_entry(sample_guild_id, "w")
    normal_r, priority_r = dict_manager.get_entries(sample_guild_id)
    normal_s, priority_s = dict_manager.get_sound_entries(sample_guild_id)
    assert len(normal_r) + len(priority_r) == 0
    assert len(normal_s) + len(priority_s) == 0

  def test_remove_guild(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "w", "よみ")
    dict_manager.remove_guild(sample_guild_id)
    normal, priority = dict_manager.get_entries(sample_guild_id)
    assert len(normal) + len(priority) == 0

  def test_priority_word_detection(self, dict_manager, sample_guild_id):
    dict_manager.add(sample_guild_id, "<@!12345>", "めんしょん")
    normal, priority = dict_manager.get_entries(sample_guild_id)
    assert dict(normal + priority).get("<@!12345>") == "めんしょん"
    assert len(priority) >= 1

  def test_add_sound_with_full_match_and_trigger(self, dict_manager, sample_guild_id):
    dict_manager.add_sound(sample_guild_id, "w", "sid_1", full_match=False, trigger_user_id="111")
    normal, priority = dict_manager.get_sound_entries(sample_guild_id)
    items = [(w, sid, fm, uid) for w, sid, fm, uid in normal + priority]
    assert ("w", "sid_1", 0, "111") in items
