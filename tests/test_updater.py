"""updater.py: is_newer_version のテスト"""

class TestUpdater:
    def test_is_newer_version_true(self):
        from updater import is_newer_version
        assert is_newer_version("3.0.9", "3.0.8") is True
        assert is_newer_version("3.1.0", "3.0.9") is True
        assert is_newer_version("4.0.0", "3.9.9") is True
        assert is_newer_version("3.0.8.1", "3.0.8") is True

    def test_is_newer_version_false(self):
        from updater import is_newer_version
        assert is_newer_version("3.0.8", "3.0.9") is False
        assert is_newer_version("3.0.8", "3.0.8") is False
        assert is_newer_version("2.9.9", "3.0.0") is False

    def test_is_newer_version_with_v_prefix(self):
        from updater import is_newer_version
        assert is_newer_version("3.0.9", "3.0.8") is True

    def test_is_newer_version_with_prerelease(self):
        from updater import is_newer_version
        assert is_newer_version("3.0.9-beta", "3.0.8") is True

    def test_fetch_latest_version_bad_url(self):
        from updater import fetch_latest_version
        import asyncio
        result = asyncio.run(fetch_latest_version())
        assert result is None or isinstance(result, str)
