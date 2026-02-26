import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import os
import time

class DataCollector(Node):
    def __init__(self):
        super().__init__('data_collector')
        
        # 1. Set up the directory to save your dataset
        self.save_dir = os.path.expanduser('~/swarm_ws/dataset/raw_images')
        os.makedirs(self.save_dir, exist_ok=True)
        self.get_logger().info(f"Dataset will be saved to: {self.save_dir}")
        
        # Variables for timing and counting
        self.bridge = CvBridge()
        self.image_count = 0
        self.last_save_time = time.time()
        self.save_interval = 1.0  # Save 1 image every 1 second
        
        # 2. Subscribe to the Gazebo camera
        self.subscription = self.create_subscription(
            Image,
            '/rover_camera/image_raw',
            self.image_callback,
            10)
            
        # 3. Publisher to drive the rover
        self.cmd_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Timer to continuously send movement commands (10 times a second)
        self.timer = self.create_timer(0.1, self.move_rover)

    def move_rover(self):
        # Create a Twist message to tell the rover how fast to go
        msg = Twist()
        msg.linear.x = 0.2  # Drive straight forward at 0.2 m/s
        msg.angular.z = 0.0 # Do not turn
        self.cmd_publisher.publish(msg)

    def image_callback(self, msg):
        current_time = time.time()
        
        # Check if 1 second has passed since the last photo
        if current_time - self.last_save_time >= self.save_interval:
            try:
                # Convert ROS format to OpenCV format
                cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
                
                # Generate a sequential filename (e.g., sim_image_0001.jpg)
                filename = os.path.join(self.save_dir, f"sim_image_{self.image_count:04d}.jpg")
                
                # Save the image
                cv2.imwrite(filename, cv_image)
                self.get_logger().info(f"Captured: {filename}")
                
                # Update counters
                self.image_count += 1
                self.last_save_time = current_time
                
            except Exception as e:
                self.get_logger().error(f"Failed to process image: {e}")

def main(args=None):
    rclpy.init(args=args)
    data_collector = DataCollector()
    
    try:
        rclpy.spin(data_collector)
    except KeyboardInterrupt:
        pass
        
    # Stop the rover safely when you press Ctrl+C
    stop_msg = Twist()
    data_collector.cmd_publisher.publish(stop_msg)
    
    data_collector.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
