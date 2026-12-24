# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

import math

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Bool


class StuckDetector(Node):

    def __init__(self):
        super().__init__('stuck_detector')        # ノード名
        self.get_logger().info('started')

        self.cmd_linear = 0.0
        self.cmd_angular = 0.0
        self.odom_x = None
        self.odom_y = None

        self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        self.start_x = None
        self.start_y = None
        self.start_time = None

        self.pub = self.create_publisher(Bool, '/stuck', 10)  # パブリッシャー
        self.create_timer(0.5, self.check)  # タイマー

        self.declare_parameter('check_period', 3.0)
        self.declare_parameter('min_speed', 0.05)
        self.declare_parameter('stuck_ratio', 0.2)
        self.check_period = self.get_parameter('check_period').value
        self.min_speed = self.get_parameter('min_speed').value
        self.stuck_ratio = self.get_parameter('stuck_ratio').value

    def cmd_vel_callback(self, msg):
        self.cmd_linear = msg.linear.x
        self.cmd_angular = msg.angular.z

    def odom_callback(self, msg):
        self.odom_x = msg.pose.pose.position.x
        self.odom_y = msg.pose.pose.position.y

    def check(self):
        msg = Bool()
        msg.data = False

        if self.odom_x is None:  # 位置情報がまだ届いていなければ判定しない
            return

        if abs(self.cmd_linear) < self.min_speed:          # 止まれと言われているなら、スタックではない
            self.start_time = None
            self.pub.publish(msg)
            return

        now = self.get_clock().now()

        if self.start_time is None:  # 今の位置と時刻を覚える
            self.start_time = now
            self.start_x = self.odom_x
            self.start_y = self.odom_y
            return

        elapsed = (now - self.start_time).nanoseconds / 1e9
        if elapsed < self.check_period:
            return

        # 進んだ距離と進んでいるはずの距離を比べる
        distance = math.hypot(self.odom_x - self.start_x, self.odom_y - self.start_y)
        expected = abs(self.cmd_linear) * elapsed
        if distance < expected * self.stuck_ratio:
            msg.data = True
            self.get_logger().warn(f'stuck: moved {distance:.2f} m in {elapsed:.1f} s')

        self.start_time = now  # 次の判定へ
        self.start_x = self.odom_x
        self.start_y = self.odom_y
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = StuckDetector()              # クラスからノードを作る
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
