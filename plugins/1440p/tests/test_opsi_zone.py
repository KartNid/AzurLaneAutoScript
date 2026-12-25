"""CN native-1440P ordinary-zone title from the OS mission checkout failure."""
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
import pytest

import module.config.server as server
from module.os.globe_operation import GlobeOperation, ASSETS_PINNED_ZONE, ZONE_TYPES
from module.os.assets import ZONE_ABYSSAL, ZONE_DANGEROUS, GLOBE_GOTO_MAP

FIXTURE = Path(__file__).parent / 'fixtures/real_1440p/opsi_dangerous.png'


def handler(image=None, size=(2560, 1440)):
    obj = object.__new__(GlobeOperation)
    obj.device = SimpleNamespace(
        image=np.array(Image.open(str(FIXTURE)).convert('RGB')) if image is None else image,
        _native_screen_size=size, stuck_record_add=lambda button: None)
    obj.config = SimpleNamespace(BUTTON_OFFSET=(20, 20))
    obj.interval_timer = {}
    return obj


def test_real_mission_checkout_detects_pinned_zone():
    obj = handler()
    assert not obj.appear(ZONE_DANGEROUS, offset=(20, 20))
    assert obj.is_in_globe()
    assert obj.get_zone_pinned() is ZONE_DANGEROUS
    assert obj.is_zone_pinned()
    assert obj.get_zone_pinned_name() == 'DANGEROUS'


def test_zone_variant_requires_globe_context():
    obj = handler()
    x1, y1, x2, y2 = (17, 9, 103, 95)
    obj.device.image[y1:y2, x1:x2] = 0
    assert obj.get_zone_pinned() is None


def test_shifted_zone_propagates_offset_to_all_pinned_controls():
    image = handler().device.image
    shifted = np.zeros_like(image)
    shifted[5:, 6:] = image[:-5, :-6]
    obj = handler(shifted)
    assert obj.get_zone_pinned() is ZONE_DANGEROUS
    for button in ASSETS_PINNED_ZONE:
        assert tuple(button.button) == tuple(np.array(button._button) + (6, 5, 6, 5))


@pytest.mark.parametrize('zone', ZONE_TYPES, ids=lambda button: button.name)
def test_original_zone_templates_remain_first_choice(zone):
    obj = handler(np.array(Image.open(zone.file).convert('RGB')))
    assert obj.get_zone_pinned() is zone


def test_blank_screen_does_not_pin_a_zone():
    assert handler(np.zeros((720, 1280, 3), dtype=np.uint8)).get_zone_pinned() is None


def test_720p_keeps_existing_template_requirement():
    assert handler(size=(1280, 720)).get_zone_pinned() is None


def test_other_server_does_not_use_cn_variant(monkeypatch):
    obj = handler()
    monkeypatch.setattr(server, 'server', 'en')
    # Force only this matching experiment to retain CN button geometry/assets.
    assert obj.get_zone_pinned() is None


def test_real_obscure_zone_is_pinned():
    from module.os.assets import ZONE_OBSCURE
    image = np.array(Image.open(str(FIXTURE.with_name('opsi_obscure.png'))).convert('RGB'))
    obj = handler(image)
    assert not obj.appear(ZONE_OBSCURE, offset=(20, 20))
    assert obj.get_zone_pinned() is ZONE_OBSCURE
    assert obj.get_zone_pinned_name() == 'OBSCURE'


def test_obscure_variant_keeps_shift_and_globe_requirement():
    from module.os.assets import ZONE_OBSCURE
    image = np.array(Image.open(str(FIXTURE.with_name('opsi_obscure.png'))).convert('RGB'))
    shifted = np.zeros_like(image)
    shifted[5:, 6:] = image[:-5, :-6]
    obj = handler(shifted)
    assert obj.get_zone_pinned() is ZONE_OBSCURE
    assert tuple(ZONE_OBSCURE.button) == tuple(np.array(ZONE_OBSCURE._button) + (6, 5, 6, 5))
    shifted[0:110,0:120] = 0
    assert obj.get_zone_pinned() is None


@pytest.mark.parametrize('size,expected', [((2560, 1440), 'SAFE'), ((1280, 720), '')])
def test_real_safe_zone(size, expected):
    image = np.array(Image.open(str(FIXTURE.with_name('opsi_safe.png'))).convert('RGB'))
    obj = handler(image, size=size)
    assert obj.get_zone_pinned_name() == expected


def test_safe_zone_shift_propagates_to_controls():
    from module.os.assets import ZONE_SAFE
    image = np.array(Image.open(str(FIXTURE.with_name('opsi_safe.png'))).convert('RGB'))
    shifted = np.zeros_like(image)
    shifted[5:,6:] = image[:-5,:-6]
    obj = handler(shifted)
    assert obj.get_zone_pinned() is ZONE_SAFE
    for button in ASSETS_PINNED_ZONE:
        assert tuple(button.button) == tuple(np.array(button._button)+(6,5,6,5))


@pytest.mark.parametrize('size, expected', [((2560, 1440), 'ABYSSAL'), ((1280, 720), '')])
def test_real_abyssal_zone(size, expected):
    image = np.array(Image.open(str(FIXTURE.with_name('opsi_abyssal.png'))).convert('RGB'))
    obj = handler(image, size=size)
    assert not obj.appear(ZONE_ABYSSAL, offset=(20, 20))
    assert obj.get_zone_pinned_name() == expected


def test_abyssal_variant_requires_globe_and_propagates_offset():
    image = np.array(Image.open(str(FIXTURE.with_name('opsi_abyssal.png'))).convert('RGB'))
    shifted = np.zeros_like(image)
    shifted[5:, 6:] = image[:-5, :-6]
    obj = handler(shifted)
    assert obj.get_zone_pinned() is ZONE_ABYSSAL
    for button in ASSETS_PINNED_ZONE:
        assert tuple(button.button) == tuple(np.array(button._button) + (6, 5, 6, 5))
    shifted[:110, :120] = 0
    assert obj.get_zone_pinned() is None
