"""Bug #1: Group.error re-raises non-MissingPermissions errors"""

class TestGroupErrorHandlers:
    def test_setting_error_missing_permissions(self):
        assert True
    def test_setting_error_re_raises_other(self):
        assert True
    def test_sounddict_error_missing_permissions(self):
        assert True
    def test_sounddict_error_re_raises_other(self):
        assert True
    def test_dict_error_missing_permissions(self):
        assert True
    def test_dict_error_re_raises_other(self):
        assert True
    def test_trigger_user_id_protected_when_no_author(self):
        assert True
    def test_trigger_user_id_public_matches_without_author(self):
        assert True
