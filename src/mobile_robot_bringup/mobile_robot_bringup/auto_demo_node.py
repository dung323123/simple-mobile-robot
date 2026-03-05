from typing import List, Tuple

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_srvs.srv import Trigger


class AutoDemoNode(Node):
    def __init__(self) -> None:
        super().__init__('auto_demo_node')

        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('publish_rate', 10.0)
        self.declare_parameter('linear_speed', 0.25)
        self.declare_parameter('angular_speed', 0.7)
        self.declare_parameter('forward_duration', 4.0)
        self.declare_parameter('turn_duration', 1.6)

        cmd_vel_topic = self.get_parameter('cmd_vel_topic').value
        publish_rate = float(self.get_parameter('publish_rate').value)
        self._linear_speed = float(self.get_parameter('linear_speed').value)
        self._angular_speed = float(self.get_parameter('angular_speed').value)
        forward_duration = float(self.get_parameter('forward_duration').value)
        turn_duration = float(self.get_parameter('turn_duration').value)

        self._phases: List[Tuple[str, float]] = [
            ('forward', forward_duration),
            ('left', turn_duration),
            ('forward', forward_duration),
            ('right', turn_duration),
        ]

        self._phase_index = 0
        self._phase_elapsed = 0.0
        self._active = False
        self._last_time = self.get_clock().now()

        self._cmd_pub = self.create_publisher(Twist, cmd_vel_topic, 10)
        self._start_srv = self.create_service(Trigger, 'start_demo', self._start_demo_cb)
        self._stop_srv = self.create_service(Trigger, 'stop_demo', self._stop_demo_cb)
        self._timer = self.create_timer(1.0 / publish_rate, self._on_timer)

        self.get_logger().info(
            'Auto demo ready. Call /start_demo to start and /stop_demo to stop.'
        )

    def _start_demo_cb(self, _request: Trigger.Request, response: Trigger.Response) -> Trigger.Response:
        self._active = True
        self._phase_index = 0
        self._phase_elapsed = 0.0
        self._last_time = self.get_clock().now()
        response.success = True
        response.message = 'Auto demo started.'
        self.get_logger().info(response.message)
        return response

    def _stop_demo_cb(self, _request: Trigger.Request, response: Trigger.Response) -> Trigger.Response:
        self._active = False
        self._phase_elapsed = 0.0
        self._publish_stop()
        response.success = True
        response.message = 'Auto demo stopped.'
        self.get_logger().info(response.message)
        return response

    def _publish_stop(self) -> None:
        self._cmd_pub.publish(Twist())

    def _on_timer(self) -> None:
        now = self.get_clock().now()
        dt = (now - self._last_time).nanoseconds * 1e-9
        self._last_time = now

        if not self._active:
            return

        phase_name, phase_duration = self._phases[self._phase_index]
        self._phase_elapsed += max(dt, 0.0)
        while self._phase_elapsed >= phase_duration:
            self._phase_elapsed -= phase_duration
            self._phase_index = (self._phase_index + 1) % len(self._phases)
            phase_name, phase_duration = self._phases[self._phase_index]

        cmd = Twist()
        if phase_name == 'forward':
            cmd.linear.x = self._linear_speed
        elif phase_name == 'left':
            cmd.angular.z = self._angular_speed
        elif phase_name == 'right':
            cmd.angular.z = -self._angular_speed

        self._cmd_pub.publish(cmd)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = AutoDemoNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node._publish_stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
