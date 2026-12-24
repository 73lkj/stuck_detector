# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node

class StuckDetector(Node):

    def __init__(self):
        super().__init__(stuck_detector)        # ノード名
                                  # ログで 'started' を出す
