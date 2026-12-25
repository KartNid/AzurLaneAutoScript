"""Small, measured 1440P template variants; retain upstream thresholds and areas."""
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import module.config.server as server
from module.base.utils import area_offset, crop
from module.ui.switch import Switch

ASSETS = Path(__file__).resolve().parent / 'assets' / 'cn'
# Each variant must keep the original search geometry. Do not reuse it for a
# similarly named button with a different region after an upstream UI update.
AREAS = {'NAV_GENERAL': (52, 436, 127, 457),
         'CLEAR_MODE_TITLE': (960, 586, 1036, 606),
         'ZONE_DANGEROUS': (87, 310, 171, 322),
         'ZONE_OBSCURE': (85, 302, 172, 322),
         'ZONE_SAFE': (85, 301, 172, 322),
         'ZONE_ABYSSAL': (85, 302, 171, 322),
         'GUILD_DISPATCH_FLEET_UNFILLED': (982, 645, 1122, 670)}


@lru_cache(maxsize=16)
def template(name):
    with Image.open(str(ASSETS / (name + '.png'))) as image:
        return np.array(image.convert('RGB'))


def match_1440p(main, button, offset=(20, 20), similarity=0.85):
    """Fallback only for measured CN controls on a normalized native 1440P frame."""
    if server.server != 'cn' or getattr(main.device, '_native_screen_size', None) != (2560, 1440):
        return False
    image = main.device.image
    if image.shape[:2] != (720, 1280) or tuple(button.area) != AREAS.get(button.name):
        return False
    if isinstance(offset, tuple):
        delta = (-offset[0], -offset[1], offset[0], offset[1]) if len(offset) == 2 else offset
    else:
        delta = (-3, -offset, 3, offset)
    search_area = np.array(button.area) + np.array(delta)
    search = crop(image, search_area, copy=False)
    variant = template(button.name)
    if search.shape[0] < variant.shape[0] or search.shape[1] < variant.shape[1]:
        return False
    _, score, _, point = cv2.minMaxLoc(cv2.matchTemplate(search, variant, cv2.TM_CCOEFF_NORMED))
    if score <= similarity:
        return False
    button._button_offset = area_offset(button._button, np.array(delta[:2]) + point)
    return True


class HighResolutionSwitch(Switch):
    def get(self, main):
        state = super().get(main)
        if state != 'unknown':
            return state
        for data in self.state_list:
            if match_1440p(main, data['check_button'], data['offset']):
                return data['state']
        return 'unknown'


def is_dock_full_popup(main):
    """Let upstream retirement handle a full-dock modal before countdown tips.

    On CN 1440P the dimmed event backdrop can match GAME_TIPS4's tiny digit.
    Require both existing dock controls; keep their thresholds and actions.
    A preparation click may leave an opening-animation frame without controls.
    """
    if server.server != 'cn' or getattr(main.device, '_native_screen_size', None) != (2560, 1440):
        return False
    if main.device.image.shape[:2] != (720, 1280):
        return False
    from module.retire.assets import RETIRE_APPEAR_1, RETIRE_APPEAR_3

    def controls_visible():
        return (main.appear(RETIRE_APPEAR_1, offset=(20, 20))
                and main.appear(RETIRE_APPEAR_3, offset=(20, 20)))

    if controls_visible():
        return True
    history = getattr(main.device, 'click_record', ())
    if history and history[-1] == 'MAP_PREPARATION':
        from module.handler.assets import GAME_TIPS4
        if main.appear(GAME_TIPS4, offset=(20, 20)):
            # Do not dismiss a modal using its transient opening frame. Refresh
            # once, then let the ordinary handlers use the same settled image.
            main.device.sleep(0.5)
            main.device.screenshot()
            return controls_visible()
    return False


def guild_dispatch_unfilled(main, upstream=False):
    """Recover the disabled dispatch label; never treat an active blue one as empty."""
    from module.guild.assets import GUILD_DISPATCH_FLEET_UNFILLED, GUILD_DISPATCH_RECOMMEND
    if (server.server != 'cn' or getattr(main.device, '_native_screen_size', None) != (2560, 1440)
            or main.device.image.shape[:2] != (720, 1280)):
        return upstream
    button = GUILD_DISPATCH_FLEET_UNFILLED
    timer = main.interval_timer.get(button.name)
    if not upstream and timer is not None and not timer.reached():
        return False
    if not main.appear(GUILD_DISPATCH_RECOMMEND, offset=(20, 20)):
        return False
    if not upstream and not match_1440p(main, button, offset=(20, 20)):
        return False
    # Same blue/count gate used by the upstream dispatch action, negated for
    # this disabled-state fallback. Keep its original threshold and count.
    if main.image_color_count(button.button, color=(82, 93, 221), threshold=20, count=500):
        return False
    if not upstream:
        main.interval_reset(button, interval=3)
    return True
