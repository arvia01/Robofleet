import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.parameter import Parameter
from action_msgs.msg import GoalStatus
from nav2_msgs.action import NavigateToPose

import json
import sys
import time
from pathlib import Path

#PICKUP = (-1.0, -1.0)     # change these points if you like
#DROPOFF = (-6.0, -1.0)
TIMEOUT = 90.0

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
        rclpy.spin_until_future_complete(self, result_future, timeout_sec=TIMEOUT)
        if not result_future.done():
            self.get_logger().error('Timed out, cancelling goal')
            cancel = handle.cancel_goal_async()
            rclpy.spin_until_future_complete(self, cancel, timeout_sec=10.0)
            return False
        response = result_future.result()
        self.get_logger().info(
            f'status={response.status} '
            f'error_code={response.result.error_code} '
            f'error_msg="{response.result.error_msg}"')
        return response.status == GoalStatus.STATUS_SUCCEEDED


def main():
    scenario = sys.argv[1] if len(sys.argv) > 1 else 'clear'
    
    pickup_input=input("Give pickup point (x,y)")
    PICKUP=tuple(map(float, pickup_input.split()))
    dropoff_input=input("Give dropoff point (x,y)")
    DROPOFF=tuple(map(float, dropoff_input.split()))

    rclpy.init()
    node = MissionRunner()

    # wait for the simulator's clock to arrive
    while node.get_clock().now().nanoseconds == 0:
        rclpy.spin_once(node)

    start = node.get_clock().now()
    picked_up = node.go_to(*PICKUP)
    delivered = picked_up and node.go_to(*DROPOFF)
    seconds = (node.get_clock().now() - start).nanoseconds / 1e9

    result = {'scenario': scenario, 'time' : time.ctime() , 'picked_up': picked_up,
              'delivered': delivered, 'sim_seconds': round(seconds, 1),
              'pickup' : PICKUP, 'dropoff' : DROPOFF }

    #Save the Mission results as a timestamped JSON File
    folder = Path.home() / 'robofleet' / 'data' / 'results'
    (folder / f'{scenario}_{int(time.time())}.json').write_text(json.dumps(result))

    #Display Mission results and shut down the node
    node.get_logger().info(f'Result: {result}')                                              
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
