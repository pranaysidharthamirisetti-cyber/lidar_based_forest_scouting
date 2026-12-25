import asyncio
import csv
import math
import os
import rclpy
from nav_msgs.msg import Odometry
from rclpy.experimental import AsyncNode


class FeedbackUpdaterNode(AsyncNode):
    def __init__(self):
        super().__init__("feedback_updater_node")
        self.declare_parameter("mode", "scored")
        self.declare_parameter("grid_size", 5.0)
        self.declare_parameter(
            "log_path",
            os.path.expanduser("~/forest_scouting_ws/scouting_runs.csv"),
        )
        # Mock ground-truth target coordinate matching amazon_patch.sdf
        self.target_xy = (10.0, 0.5)
        self.target_found = False
        self.logged_cells = set()

        self.mode = str(self.get_parameter("mode").value)
        self.grid_size = float(self.get_parameter("grid_size").value)
        self.log_path = str(self.get_parameter("log_path").value)

        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        if not os.path.exists(self.log_path):
            with open(self.log_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["mode", "gx", "gy", "x", "y", "dist_to_target", "target_found"])

        self.create_subscription(Odometry, "/scout/odom", self._on_odom, 10)

    async def _on_odom(self, msg: Odometry):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        gx, gy = int(x // self.grid_size), int(y // self.grid_size)
        cell = (gx, gy)
        dist = math.hypot(x - self.target_xy[0], y - self.target_xy[1])
        if dist < 2.0:
            self.target_found = True

        if cell not in self.logged_cells:
            self.logged_cells.add(cell)
            with open(self.log_path, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([self.mode, gx, gy, round(x, 2), round(y, 2), round(dist, 2), self.target_found])
            self.get_logger().info(f"Logged {cell} | dist={dist:.2f}m | found={self.target_found}")


async def _async_main():
    with rclpy.init():
        node = FeedbackUpdaterNode()
        await node.run()


def main():
    asyncio.run(_async_main())


if __name__ == "__main__":
    main()
