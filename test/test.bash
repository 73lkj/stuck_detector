#!/bin/bash
# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

ng () {
    echo "${1}行目のテスト失敗"
    res=1
}

res=0

dir=~
[ "$1" != "" ] && dir="$1"

cd $dir/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash

# 動いていない場合：スタックと判定され、/stuck に true が出る
timeout -s INT 12 ros2 run stuck_detector stuck_detector > /tmp/stuck_detector.log 2>&1 &
timeout 11 ros2 topic echo /stuck > /tmp/stuck_topic.log &
sleep 2
timeout -s INT 8 ros2 topic pub -r 5 /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0}}}}" > /dev/null &
timeout -s INT 8 ros2 topic pub -r 5 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}}" > /dev/null
wait
cat /tmp/stuck_detector.log
grep -q 'stuck:' /tmp/stuck_detector.log || ng "$LINENO"
grep -q 'data: true' /tmp/stuck_topic.log || ng "$LINENO"

# 止まれと指令した場合：スタックと判定されず、/stuck に false が出る
timeout -s INT 12 ros2 run stuck_detector stuck_detector > /tmp/stuck_detector.log 2>&1 &
timeout 11 ros2 topic echo /stuck > /tmp/stuck_topic.log &
sleep 2
timeout -s INT 8 ros2 topic pub -r 5 /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0}}}}" > /dev/null &
timeout -s INT 8 ros2 topic pub -r 5 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}}" > /dev/null
wait
cat /tmp/stuck_detector.log
grep -q 'stuck:' /tmp/stuck_detector.log && ng "$LINENO"
grep -q 'data: false' /tmp/stuck_topic.log || ng "$LINENO"
grep -q 'data: true' /tmp/stuck_topic.log && ng "$LINENO"

# 指令どおりに進んでいる場合：スタックと判定されない
timeout -s INT 16 ros2 run stuck_detector stuck_detector > /tmp/stuck_detector.log 2>&1 &
sleep 2
timeout -s INT 13 ros2 topic pub -r 5 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}}" > /dev/null &
for x in 0 1 2 3 4 5 ; do
    timeout -s INT 2 ros2 topic pub -r 5 /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: $x.0}}}}" > /dev/null
done
wait
cat /tmp/stuck_detector.log
grep -q 'stuck:' /tmp/stuck_detector.log && ng "$LINENO"

# パラメータで判定の間隔を変えた場合：その間隔で判定される
timeout -s INT 12 ros2 run stuck_detector stuck_detector --ros-args -p check_period:=5.0 > /tmp/stuck_detector.log 2>&1 &
sleep 2
timeout -s INT 9 ros2 topic pub -r 5 /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0}}}}" > /dev/null &
timeout -s INT 9 ros2 topic pub -r 5 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}}" > /dev/null
wait
cat /tmp/stuck_detector.log
grep -q 'in 5\.' /tmp/stuck_detector.log || ng "$LINENO"
grep -q 'in 3\.' /tmp/stuck_detector.log && ng "$LINENO"

[ "$res" = 0 ] && echo OK
exit $res
