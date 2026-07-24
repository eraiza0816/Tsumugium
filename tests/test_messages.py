"""messages.py: get_desc / build_embed / notify_owners のテスト"""

class TestMessages:
    def test_get_desc_existing_key(self):
        from messages import get_desc
        result = get_desc("commands.join.description", lang="ja")
        assert isinstance(result, str) and len(result) > 0

    def test_get_desc_en(self):
        from messages import get_desc
        result = get_desc("commands.join.description", lang="en")
        assert isinstance(result, str) and len(result) > 0

    def test_get_desc_missing_key(self):
        from messages import get_desc
        result = get_desc("nonexistent.key.path", lang="ja")
        assert result == "nonexistent.key.path"

    def test_build_embed_existing_key(self):
        from messages import build_embed
        embed = build_embed("join.success", lang="ja", vc="voice", text="text")
        assert embed.title is not None
        assert embed.color is not None

    def test_build_embed_missing_key(self):
        from messages import build_embed
        embed = build_embed("nonexistent.key", lang="ja")
        assert embed.title == "nonexistent.key"

    def test_build_embed_with_kwargs(self):
        from messages import build_embed
        embed = build_embed("version.info", lang="ja", version="1.0", last_updated="2024-01-01")
        assert embed.title is not None
        assert embed.title == "バージョン情報"
        assert embed.color is not None

    def test_build_embed_no_owners_returns(self):
        from messages import notify_owners
        import asyncio

        class MockClient:
            async def get_user(self, uid):
                return None
            async def fetch_user(self, uid):
                return None

        async def test():
            await notify_owners(MockClient(), "test", "test desc")
        asyncio.run(test())

    def test_handle_os_error(self):
        from messages import handle_os_error
        import asyncio

        class MockCtx:
            client = None
            async def edit_original_response(self, **kw):
                pass

        async def test():
            await handle_os_error(MockCtx(), OSError("test"), "test_cmd")
        asyncio.run(test())

    def test_handle_internal_error(self):
        from messages import handle_internal_error
        import asyncio

        class MockCtx:
            client = None
            async def edit_original_response(self, **kw):
                pass

        async def test():
            await handle_internal_error(MockCtx(), ValueError("test"), "test_cmd")
        asyncio.run(test())
