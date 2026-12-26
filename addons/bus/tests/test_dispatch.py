# Part of Odoo. See LICENSE file for full copyright and licensing details.

import threading
import time
from unittest.mock import Mock, patch

from odoo.tests import BaseCase

from ..models.bus import ImDispatch


class TestImDispatch(BaseCase):

    def test_websockets_subscribing_at_once_start_one_thread(self):
        dispatch = ImDispatch()
        starts = []

        def start():
            # Leave the other subscriptions the time to come in between.
            time.sleep(0.05)
            starts.append(1)

        with patch.object(dispatch, 'start', start), \
             patch.object(dispatch, 'is_alive', lambda: bool(starts)):
            subscriptions = [
                threading.Thread(
                    target=dispatch.subscribe,
                    args=(['channel'], 0, 'db', Mock(_channels=set())),
                )
                for _ in range(5)
            ]
            for subscription in subscriptions:
                subscription.start()
            for subscription in subscriptions:
                subscription.join()
        self.assertEqual(len(starts), 1)
