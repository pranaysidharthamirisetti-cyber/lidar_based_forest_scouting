import asyncio
import numpy as np
import rclpy
from rclpy.experimental import AsyncNode
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import String


class SectorScorerNode(AsyncNode):
    def __init__(self):
        super().__init__("sector_scorer_node")
        self.declare_parameter("grid_size", 5.0)
        self.grid_size = float(self.get_parameter("grid_size").value)
        self.sectors = {}

        self.create_subscription(
            PointCloud2,
            "/scout/lidar/points",
            self._on_points,
            10,
        )
        self.pub = self.create_publisher(String, "/forest/sector_scores", 10)
        self.timer = self.create_timer(2.0, self._publish_scores)

    async def _on_points(self, msg: PointCloud2):
        pts = list(
            point_cloud2.read_points(
                msg, field_names=("x", "y", "z"), skip_nans=True
            )
        )
        if not pts:
            return
        arr = np.asarray(pts, dtype=np.float32)
        gx = np.floor(arr[:, 0] / self.grid_size).astype(int)
        gy = np.floor(arr[:, 1] / self.grid_size).astype(int)
        z = arr[:, 2]

        for x, y, h in zip(gx, gy, z):
            key = (int(x), int(y))
            low, high, count = self.sectors.get(key, (h, h, 0))
            self.sectors[key] = (min(low, float(h)), max(high, float(h)), count + 1)

    async def _publish_scores(self):
        if not self.sectors:
            return
        ranked = []
        for (x, y), (low, high, count) in self.sectors.items():
            # Simple proxy: lower canopy height + moderate return density = potential gap
            gap_score = max(0.0, 20.0 - (high - low)) * np.log1p(count)
            ranked.append(((x, y), round(float(gap_score), 2)))
        ranked.sort(key=lambda item: item[1], reverse=True)

        msg = String()
        msg.data = str(ranked[:5])
        self.pub.publish(msg)
        self.get_logger().info(f"Top sectors: {msg.data}")


async def _async_main():
    with rclpy.init():
        node = SectorScorerNode()
        await node.run()


def main():
    asyncio.run(_async_main())


if __name__ == "__main__":
    main()
