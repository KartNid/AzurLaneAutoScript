"""Real CN 1440P empty guild dispatch must request the original recommendation."""
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
import pytest

from module.guild.operations import GuildOperations
from module.guild.assets import GUILD_DISPATCH_FLEET_UNFILLED, GUILD_DISPATCH_RECOMMEND

FIXTURE = Path(__file__).parent / 'fixtures/real_1440p/guild_empty.png'


def handler(name='guild_empty.png', size=(2560, 1440)):
    obj = object.__new__(GuildOperations)
    clicks = []

    def stop():
        raise StopIteration('bounded offline frame loop')

    obj.device = SimpleNamespace(image=np.array(Image.open(str(FIXTURE.with_name(name))).convert('RGB')),
                                 _native_screen_size=size, click=clicks.append,
                                 stuck_record_add=lambda button: None, screenshot=stop)
    obj.config = SimpleNamespace(BUTTON_OFFSET=(20, 20))
    obj.interval_timer = {}
    obj.handle_popup_confirm = lambda *args: False
    return obj, clicks


@pytest.mark.parametrize('frame', ['guild_empty.png', 'guild_empty_failure.png'])
def test_real_empty_fleet_requests_recommendation(frame):
    obj, clicks = handler(frame)
    assert not obj.appear(GUILD_DISPATCH_FLEET_UNFILLED, offset=(20, 20))
    assert obj.appear(GUILD_DISPATCH_RECOMMEND, offset=(20, 20))
    with pytest.raises(StopIteration):
        obj._guild_operations_dispatch_execute()
    assert clicks == [GUILD_DISPATCH_RECOMMEND]


def test_720p_retains_upstream_dispatch_behavior():
    obj, clicks = handler(size=(1280, 720))
    with pytest.raises(StopIteration):
        obj._guild_operations_dispatch_execute()
    assert clicks == []


def test_missing_recommendation_control_does_not_trigger_fallback():
    obj, clicks = handler()
    obj.device.image[210:309,1175:1280] = 0
    with pytest.raises(StopIteration):
        obj._guild_operations_dispatch_execute()
    assert clicks == []


def test_fallback_keeps_recommendation_interval():
    from alas_1440p.recognition import guild_dispatch_unfilled
    obj, _ = handler()
    assert guild_dispatch_unfilled(obj)
    assert not guild_dispatch_unfilled(obj)


def test_fallback_rejects_active_blue_dispatch_state(monkeypatch):
    import alas_1440p.recognition as recognition
    obj, _ = handler()
    monkeypatch.setattr(recognition, 'match_1440p', lambda *args, **kwargs: True)
    obj.image_color_count = lambda *args, **kwargs: True
    assert not recognition.guild_dispatch_unfilled(obj)


def test_other_servers_do_not_use_variant(monkeypatch):
    import module.config.server as server
    from alas_1440p.recognition import guild_dispatch_unfilled
    obj, _ = handler()
    monkeypatch.setattr(server, 'server', 'en')
    assert not guild_dispatch_unfilled(obj)


def test_real_filled_fleet_does_not_recommend_again():
    from module.guild.assets import GUILD_DISPATCH_FLEET
    obj, clicks = handler('guild_filled.png')
    assert obj.appear(GUILD_DISPATCH_FLEET_UNFILLED, offset=(20, 20))
    with pytest.raises(StopIteration):
        obj._guild_operations_dispatch_execute()
    assert clicks == [GUILD_DISPATCH_FLEET]


def test_720p_preserves_successful_upstream_result():
    from alas_1440p.recognition import guild_dispatch_unfilled
    obj, _ = handler(size=(1280, 720))
    assert guild_dispatch_unfilled(obj, upstream=True)
