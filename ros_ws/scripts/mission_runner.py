import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.parameter import Parameter
from action_msgs.msg import GoalStatus
from nav2_msgs.action import NavigateToPose

PICKUP = (-1.0, -1.0)     # change these points if you like
DROPOFF = (-6.0, -1.0)


class MissionRunner(Node):
    def __init__(self):
        super().__init__('mission_runner', parameter_overrides=[
            Parameter('use_sim_time', value=True)
        ])
        self.client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

    def go_to(self, x, y):
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.orientation.w = 1.0

        if not self.client.wait_for_server(timeout_sec=10.0):
            self.get_logger().error('Nav2 action server not available')
            return False

        send_future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)
        handle = send_future.result()
        if not handle.accepted:
            self.get_logger().error('Goal rejected')
            return False

        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        response = result_future.result()
        self.get_logger().info(
            f'status={response.status} '
            f'error_code={response.result.error_code} '
            f'error_msg="{response.result.error_msg}"')
        return response.status == GoalStatus.STATUS_SUCCEEDED


def main():
    rclpy.init()
    node = MissionRunner()

    picked_up = node.go_to(*PICKUP)
    node.get_logger().info(f'Pickup success: {picked_up}')

    if picked_up:
        delivered = node.go_to(*DROPOFF)
        node.get_logger().info(f'Drop-off success: {delivered}')
    else:
        node.get_logger().error('Pickup failed, skipping drop-off')

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()