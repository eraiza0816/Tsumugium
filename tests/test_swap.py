import sqlite3


def _conn():
  conn = sqlite3.connect(":memory:")
  conn.execute("""
    CREATE TABLE dict (
      guild_id TEXT NOT NULL,
      word TEXT NOT NULL,
      reading TEXT,
      sound_id TEXT,
      is_priority INTEGER NOT NULL DEFAULT 0,
      full_match INTEGER NOT NULL DEFAULT 1,
      trigger_user_id TEXT DEFAULT NULL,
      added_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now')),
      PRIMARY KEY (guild_id, word)
    )
  """)
  conn.commit()
  return conn


class TestPreprocessText:
  """swap.preprocess_text: テキスト前処理パイプライン"""

  def test_basic_text_no_replacements(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("hello world", 1, conn, {}, None, [])
    assert "hello" in result
    assert "world" in result

  def test_priority_dict_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,?,NULL,1,1,NULL)", ("1", "hello", "こんにちは"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("hello world", 1, conn, {}, None, [])
    assert "こんにちは" in result
    assert "hello" not in result

  def test_full_match_sound(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,NULL,?,1,1,NULL)", ("1", "hello world", "sid_001"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("hello world", 1, conn, {}, None, [])
    assert sound_id == "sid_001"

  def test_partial_match_sound(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,NULL,?,1,0,NULL)", ("1", "hello", "sid_002"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("hello world", 1, conn, {}, None, [])
    assert sound_id == "sid_002"

  def test_full_match_sound_with_trigger(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict VALUES (?,?,NULL,?,1,1,?,strftime('%s','now'))", ("1", "secret", "sid_003", "42"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("secret", 1, conn, {}, None, [], author_id=42)
    assert sound_id == "sid_003"

  def test_full_match_sound_wrong_trigger_does_not_match(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict VALUES (?,?,NULL,?,1,1,?,strftime('%s','now'))", ("1", "secret", "sid_003", "42"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("secret", 1, conn, {}, None, [], author_id=99)
    assert sound_id is None

  def test_full_match_sound_trigger_protected_when_no_author(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict VALUES (?,?,NULL,?,1,1,?,strftime('%s','now'))", ("1", "secret", "sid_003", "42"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("secret", 1, conn, {}, None, [], author_id=None)
    assert sound_id is None

  def test_full_match_sound_no_trigger_matches_without_author(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,NULL,?,1,1,NULL)", ("1", "public", "sid_004"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("public", 1, conn, {}, None, [], author_id=None)
    assert sound_id == "sid_004"

  def test_mention_detection(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("<@!12345>", 1, conn, {}, None, [], mentions=[])
    assert "メンション" in result

  def test_url_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("check https://www.youtube.com/watch?v=test", 1, conn, {}, None, [])
    assert "ユーチューブ" in result

  def test_spoiler_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("hello ||spoiler|| world", 1, conn, {}, None, [])
    assert "ネタバレ" in result

  def test_strikethrough_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("hello ~~strike~~ world", 1, conn, {}, None, [])
    assert "取り消し線" in result

  def test_code_block_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("```code here```", 1, conn, {}, None, [])
    assert "コードブロック" in result

  def test_inline_code_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("hello `code` world", 1, conn, {}, None, [])
    assert "コードブロック" in result

  def test_custom_emoji_detection(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("<a:hello:12345>", 1, conn, {}, None, [])
    assert result != ""

  def test_www_to_wara(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("www", 1, conn, {}, None, [])
    assert "わら" in result

  def test_newline_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("hello\nworld", 1, conn, {}, None, [])
    assert "," in result

  def test_replaced_ranges_tracking(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,?,NULL,1,1,NULL)", ("1", "good", "グッド"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("good morning", 1, conn, {}, None, [])
    assert len(ranges) >= 1
    for start, end in ranges:
      assert 0 <= start < end <= len(result)

  def test_emoji_ja_mapping(self):
    from swap import preprocess_text
    conn = _conn()
    emoji_ja = {"😀": "にこにこ"}
    result, ranges, sound_id = preprocess_text("hello 😀 world", 1, conn, emoji_ja, None, [])
    assert "にこにこ" in result

  def test_image_attachment(self):
    from swap import preprocess_text
    conn = _conn()

    class MockAtt:
      filename = "photo.png"
    result, ranges, sound_id = preprocess_text("check this", 1, conn, {}, None, [MockAtt()])
    assert "画像ファイル" in result

  def test_audio_attachment(self):
    from swap import preprocess_text
    conn = _conn()

    class MockAtt:
      filename = "audio.mp3"
    result, ranges, sound_id = preprocess_text("listen", 1, conn, {}, None, [MockAtt()])
    assert "音声ファイル" in result

  def test_video_attachment(self):
    from swap import preprocess_text
    conn = _conn()

    class MockAtt:
      filename = "video.mp4"
    result, ranges, sound_id = preprocess_text("watch", 1, conn, {}, None, [MockAtt()])
    assert "動画ファイル" in result

  def test_unknown_attachment(self):
    from swap import preprocess_text
    conn = _conn()

    class MockAtt:
      filename = "document.pdf"
    result, ranges, sound_id = preprocess_text("file", 1, conn, {}, None, [MockAtt()])
    assert "添付ファイル" in result

  def test_normal_dict_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,?,NULL,0,0,NULL)", ("1", "world", "せかい"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("hello world", 1, conn, {}, None, [])
    assert "せかい" in result
    assert "せかい" not in "hello world"

  def test_common_dict_replacement(self):
    from swap import preprocess_text
    conn = _conn()
    conn.execute("INSERT INTO dict (guild_id, word, reading, sound_id, is_priority, full_match, trigger_user_id) VALUES (?,?,?,NULL,0,0,NULL)", ("__common__", "common", "きょうつう"))
    conn.commit()
    result, ranges, sound_id = preprocess_text("common word", 1, conn, {}, None, [])
    assert "きょうつう" in result

  def test_empty_text(self):
    from swap import preprocess_text
    conn = _conn()
    result, ranges, sound_id = preprocess_text("", 1, conn, {}, None, [])
    assert result == ""

  def test_empty_text_with_attachment(self):
    from swap import preprocess_text
    conn = _conn()

    class MockAtt:
      filename = "image.png"
    result, ranges, sound_id = preprocess_text("", 1, conn, {}, None, [MockAtt()])
    assert "画像ファイル" in result

  def test_mention_with_guild(self):
    from swap import preprocess_text
    conn = _conn()

    class MockMember:
      display_name = "TestUser"
      id = 12345

    class MockGuild:
      def get_member(self, uid):
        return MockMember() if uid == 12345 else None
      def get_channel(self, cid):
        return None
      def get_role(self, rid):
        return None

    result, ranges, sound_id = preprocess_text(
      "<@!12345>", 1, conn, {}, MockGuild(), [],
      mentions=[MockMember()]
    )
    assert "TestUser" in result or "メンション" in result

  def test_channel_link_with_guild(self):
    from swap import preprocess_text
    conn = _conn()

    class MockChannel:
      name = "general"

    class MockGuild:
      def get_channel(self, cid):
        return MockChannel() if cid == 999 else None
      def get_member(self, uid):
        return None
      def get_role(self, rid):
        return None

    result, ranges, sound_id = preprocess_text("<#999>", 1, conn, {}, MockGuild(), [])
    assert "general" in result

  def test_is_priority_word_emoji(self):
    from word_dict import _is_priority_word
    assert _is_priority_word("<:custom:12345>")
    assert _is_priority_word("<@!12345>")
    assert _is_priority_word("<#12345>")

  def test_is_priority_word_normal(self):
    from word_dict import _is_priority_word
    assert not _is_priority_word("hello")

  def test_is_emoji_word(self):
    from word_dict import _is_emoji_word
    assert _is_emoji_word("😀")
    assert _is_emoji_word("❤️")
    assert not _is_emoji_word("hello")

  def test_filter_entries(self):
    from word_dict import _filter_entries
    entries = {"hello": "こんにちは", "world": "せかい", "help": "たすけて"}
    result = _filter_entries(entries, "hel")
    assert len(result) >= 2
    assert result[0][0] == "hello"
    assert "hello" in [r[0] for r in result]

  def test_normalize(self):
    from word_dict import _normalize
    assert _normalize("Hello") == "hello"
    assert _normalize("ＨＥＬＬＯ") == "hello"
    assert _normalize("ＡＢＣ") == "abc"

  def test_is_priority_url_word(self):
    from word_dict import _is_priority_word
    assert _is_priority_word("https://www.youtube.com/watch?v=test")
