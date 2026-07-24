import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault("DISCORD_BOT_TOKEN", "test_token")
os.environ.setdefault("MESSAGES_DIR", "messages")
os.environ.setdefault("SPEAKERS_JSON", "db/speakers.json")
os.environ.setdefault("EMOJI_JA_JSON", "db/emoji_ja.json")
os.environ.setdefault("DEFAULT_SPEAKER", "8")
os.environ.setdefault("OWNER_IDS", "")


@pytest.fixture
def temp_db():
  """Provide a temporary SQLite database path. Cleans up after test."""
  with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
    db_path = f.name
  yield db_path
  os.unlink(db_path)


@pytest.fixture
def server_config(temp_db):
  from server_config import ServerConfig
  return ServerConfig(temp_db)


@pytest.fixture
def dict_manager(temp_db):
  from word_dict import DictManager
  return DictManager(temp_db)


@pytest.fixture
def sample_guild_id():
  return 1234567890


@pytest.fixture
def mock_interaction():
  """Minimal mock for discord.Interaction sufficient for error handler tests."""
  import types

  class MockChannel:
    id = 1111111111
    mention = "<#1111111111>"

    async def send(self, *args, **kwargs):
      pass

  class MockUser:
    id = 2222222222
    display_name = "TestUser"
    bot = False

    async def send(self, *args, **kwargs):
      pass

  class MockMember(MockUser):
    guild_permissions = types.SimpleNamespace(manage_guild=True)

  class MockGuild:
    id = 1234567890
    me = MockMember()

    def get_channel(self, channel_id):
      return MockChannel()

    def get_member(self, user_id):
      return MockMember()

  class MockClient:
    async def get_user(self, uid):
      return None
    async def fetch_user(self, uid):
      return None

  class MockCommand:
    name = "test_command"

  edited = []

  class MockCtx:
    client = MockClient()
    guild = MockGuild()
    user = MockUser()
    channel = MockChannel()
    command = MockCommand()
    _responded = False

    async def response_defer(self, ephemeral=False):
      self._responded = True

    async def edit_original_response(self, embed=None, view=None, **kwargs):
      edited.append(embed)

    async def response_send_message(self, embed=None, ephemeral=False):
      pass

    @property
    def response(self):
      return types.SimpleNamespace(
        defer=self.response_defer,
        send_message=self.response_send_message,
      )

  ctx = MockCtx()
  ctx.edited = edited
  return ctx
