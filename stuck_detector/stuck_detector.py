# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node

class StuckDetector(Node):

    def __init__(self):
        super().__init__('stuck_detector')        # ノード名
        self.get_logger().info('started')

def main():
    rclpy.init()
    node = class StuckDetector(Node)              # クラスからノードを作る
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()