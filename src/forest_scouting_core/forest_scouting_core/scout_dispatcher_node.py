import ast
import asyncio
import math
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.experimental import AsyncNode
from std_msgs.msg import String


class ScoutDispatcherNode(AsyncNode):
    def __init__(self):
        super().__init__("scout_dispatcher_node")
        self.declare_parameter("mode", "scored")  # "scored" or "lawnmower"
        self.declare_parameter("grid_size", 5.0)
        self.mode = str(self.get_parameter("mode").value)
        self.grid_size = float(self.get_parameter("grid_size").value)

        self.pose = (0.0, 0.0, 0.0)
        self.visited = set()
        self.ranked_sectors = []
        self.lawnmower_goals = [
            (1, 0), (2, 0), (3, 0),
            (3, 1), (2, 1), (1, 1),
            (1, -1), (2, -1), (3, -1),
        ]
        self.lawnmower_idx = 0

        self.create_subscription(String, "/forest/sector_scores", self._on_scores, 10)
        self.create_subscription(Odometry, "/scout/odom", self._on_odom, 10)
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.timer = self.create_timer(0.2, self._control_loop)

    async def _on_scores(self, msg: String):
        try:
            parsed = ast.literal_eval(msg.data)
            self.ranked_sectors = [tuple(item[0]) for item in parsed if len(item) == 2]
        except (ValueError, SyntaxError):
            pass

    async def _on_odom(self, msg: Odometry):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        self.pose = (p.x, p.y, yaw)

    def _pick_target_sector(self):
        if self.mode == "lawnmower":
            while self.lawnmower_idx < len(self.lawnmower_goals):
                cell = self.lawnmower_goals[self.lawnmower_idx]
                self.lawnmower_idx += 1
                if cell not in self.visited:
                    return cell
            return None

        for cell in self.ranked_sectors:
            if cell not in self.visited:
                return cell
        return None

    async def _control_loop(self):
        target_cell = self._pick_target_sector()
        cmd = Twist()
        if target_cell is None:
            self.cmd_pub.publish(cmd)
            return

        gx, gy = target_cell
        tx = (gx + 0.5) * self.grid_size
        ty = (gy + 0.5) * self.grid_size
        x, y, yaw = self.pose

        dx, dy = tx - x, ty - y
        dist = math.hypot(dx, dy)
        if dist < 1.2:
            self.visited.add(target_cell)
            self.cmd_pub.publish(cmd)
            self.get_logger().info(f"Visited sector {target_cell} (mode={self.mode})")
            return

        heading_err = math.atan2(math.atan2(dy, dx) - yaw, math.cos(math.atan2(dy, dx) - yaw))
        cmd.angular.z = max(-0.8, min(0.8, 1.5 * heading_err))
        cmd.linear.x = 0.6 if abs(heading_err) < 0.4 else 0.15
        self.cmd_pub.publish(cmd)


async def _async_main():
    with rclpy.init():
        node = ScoutDispatcherNode()
        await node.run()


def main():
    asyncio.run(_async_main())


if __name__ == "__main__":
    main()
