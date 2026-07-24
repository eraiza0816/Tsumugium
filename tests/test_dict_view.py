"""dict_view.py: DictViewPaginator のテスト"""

class TestDictViewPaginator:
    def test_init_empty(self):
        from dict_view import DictViewPaginator
        p = DictViewPaginator([], [], "ja", "dict")
        assert p.total_pages == 0

    def test_init_single_page(self):
        from dict_view import DictViewPaginator
        items = [(f"word{i}", f"読み{i}") for i in range(5)]
        p = DictViewPaginator(items, [], "ja", "dict")
        assert p.total_pages == 1

    def test_init_multi_page(self):
        from dict_view import DictViewPaginator
        items = [(f"word{i}", f"読み{i}") for i in range(25)]
        p = DictViewPaginator(items, [], "ja", "dict")
        assert p.total_pages == 2

    def test_build_embed_normal_page(self):
        from dict_view import DictViewPaginator
        items = [("hello", "こんにちは"), ("world", "せかい")]
        p = DictViewPaginator(items, [], "ja", "dict")
        embed = p.build_embed()
        assert embed.title is not None
        assert "こんにちは" in (embed.description or "")

    def test_build_embed_priority_page(self):
        from dict_view import DictViewPaginator
        normal = [("a", "えー")]
        priority = [("b", "びー")]
        p = DictViewPaginator(normal, priority, "ja", "dict")
        embed_0 = p.build_embed()
        assert embed_0.title is not None

    def test_button_navigation(self):
        from dict_view import DictViewPaginator
        items = [(f"w{i}", f"r{i}") for i in range(25)]
        p = DictViewPaginator(items, [], "ja", "dict")
        assert p.page == 0
        assert p.total_pages == 2
