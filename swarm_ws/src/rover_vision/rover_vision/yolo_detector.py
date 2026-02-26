import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO

class YoloDetector(Node):
    def __init__(self):
        super().__init__('yolo_detector')
        
        # 1. Subscribe to the Gazebo camera topic
        self.subscription = self.create_subscription(
            Image,
            '/rover_camera/image_raw',
            self.image_callback,
            10)
        self.subscription  # prevent unused variable warning
        
        # 2. Initialize CV Bridge
        self.bridge = CvBridge()
        
        # 3. Load the YOLOv8 model
        # IMPORTANT: Change this path to where your best.pt is located on your Ubuntu machine!
        model_path = '/home/sreelm10/swarm_ws/best.pt' 
        self.get_logger().info(f"Loading YOLOv8 model from {model_path}...")
        self.model = YOLO(model_path)
        self.get_logger().info("Model loaded successfully. Waiting for images...")

    def image_callback(self, msg):
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            
            # Run YOLOv8 inference
            # conf=0.5 filters out weak detections
            results = self.model(cv_image, conf=0.5)
            
            # Draw bounding boxes on the image
            annotated_frame = results[0].plot()
            
            # Display the result in an OpenCV window
            cv2.imshow("Spot-and-Treat AI Vision", annotated_frame)
            cv2.waitKey(1) # Required to refresh the OpenCV window
            
        except Exception as e:
            self.get_logger().error(f"Error processing image: {e}")

def main(args=None):
    rclpy.init(args=args)
    yolo_detector = YoloDetector()
    
    try:
        rclpy.spin(yolo_detector)
    except KeyboardInterrupt:
        pass
        
    # Clean up
    yolo_detector.destroy_node()
    cv2.destroyAllWindows()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
