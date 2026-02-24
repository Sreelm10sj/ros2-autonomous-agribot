import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO
import time
import os
import math

class SpotAndTreat(Node):
    def __init__(self):
        super().__init__('spot_and_treat')
        
        self.model_path = os.path.expanduser('~/swarm_ws/best.pt')
        self.model = YOLO(self.model_path)
        self.bridge = CvBridge()
        
        self.publisher_cmd = self.create_publisher(Twist, '/cmd_vel', 10)
        self.sub_down = self.create_subscription(Image, '/rover_camera/image_raw', self.down_callback, 10)
        self.sub_odom = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        
        self.current_y = 0.75 
            
        self.state = 'DRIVING'   
        
        self.spray_start_time = 0.0
        self.spray_duration = 3.0 
        self.spray_left_active = False
        self.spray_right_active = False
        self.last_spray_time = 0.0
        self.cooldown_duration = 1.0 
        
        # Dynamic Field Variables
        self.pass_count = 1
        self.pass_start_time = time.time()
        self.plants_seen_this_pass = False
        
        self.last_plant_time = time.time()
        self.end_of_row_timeout = 7.0  
        self.turn_step = 0
        self.turn_step_time = 0.0
        
        self.broad_y1, self.broad_y2 = 400, 680
        self.tripwire_y1, self.tripwire_y2 = 530, 550
        self.left_x1, self.left_x2 = 200, 700
        self.right_x1, self.right_x2 = 1220, 1720

        self.get_logger().info("System Cleaned & Initialized. Dynamic Field Scanning Active!")

    def odom_callback(self, msg):
        self.current_y = msg.pose.pose.position.y

    def drive_forward(self):
        msg = Twist()
        msg.linear.x = 0.25 
        
        target_y = 0.75 + ((self.pass_count - 1) * 3.0)
        error = target_y - self.current_y
        steer_direction = 1.0 if self.pass_count % 2 != 0 else -1.0
        
        raw_steer = error * 0.5 * steer_direction
        msg.angular.z = max(-0.4, min(0.4, raw_steer))
        
        self.publisher_cmd.publish(msg)

    def stop_rover(self):
        msg = Twist()
        msg.linear.x = 0.0
        msg.angular.z = 0.0
        self.publisher_cmd.publish(msg)

    def draw_text(self, img, text, pos, font=cv2.FONT_HERSHEY_DUPLEX, font_size=1.0, color=(255, 255, 255), thickness=2):
        """Helper function to draw beautiful anti-aliased text."""
        # cv2.LINE_AA smooths the edges of the text to make it look professional
        cv2.putText(img, text, pos, font, font_size, color, thickness, cv2.LINE_AA)

    def down_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        current_time = time.time()
        h, w, _ = cv_image.shape

        if self.state == 'FINISHED':
            total_rows = (self.pass_count - 1) * 2
            # Example: Adjust the 1.5 to make it bigger/smaller, 4 controls the thickness
            self.draw_text(cv_image, f"FIELD COMPLETE! (~{total_rows} Rows Cleared)", (150, 500), cv2.FONT_HERSHEY_DUPLEX, 1.5, (0, 255, 0), 4)
            self.stop_rover()
            cv2.imshow("Spot-and-Treat HUD", cv_image)
            cv2.waitKey(1)
            return

        # STATE 1: SPRAYING
        if self.state == 'SPRAYING':
            time_elapsed = current_time - self.spray_start_time
            if time_elapsed >= self.spray_duration:
                self.state = 'DRIVING'
                self.last_spray_time = current_time 
                self.last_plant_time = current_time 
                self.spray_left_active = False
                self.spray_right_active = False
            else:
                self.stop_rover()
                overlay = cv_image.copy()
                cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
                cv_image = cv2.addWeighted(overlay, 0.4, cv_image, 0.6, 0)

                time_left = self.spray_duration - time_elapsed
                self.draw_text(cv_image, f"!!! SPRAYING WEEDS BROO !!! : {time_left:.1f}s !!!", (500, 150), cv2.FONT_HERSHEY_DUPLEX, 1.3, (0, 255, 255), 3)

                if self.spray_left_active:
                    cv2.rectangle(cv_image, (self.left_x1, self.broad_y1), (self.left_x2, self.broad_y2), (0, 0, 200), -1)
                    self.draw_text(cv_image, ">>> LEFT NOZZLE <<<", (220, 450), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 2)
                if self.spray_right_active:
                    cv2.rectangle(cv_image, (self.right_x1, self.broad_y1), (self.right_x2, self.broad_y2), (0, 0, 200), -1)
                    self.draw_text(cv_image, ">>> RIGHT NOZZLE <<<", (1240, 450), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 2)

        # STATE 2: TURNING
        elif self.state == 'TURNING':
            elapsed = current_time - self.turn_step_time
            direction = 1.0 if self.pass_count % 2 != 0 else -1.0 
            next_aisle_y = 0.75 + (self.pass_count * 3.0)
            
            msg = Twist()
            if self.turn_step == 0:
                msg.angular.z = 0.6 * direction
                if elapsed > 3.57:
                    self.turn_step = 1
                    self.turn_step_time = current_time
            elif self.turn_step == 1:
                msg.linear.x = 0.3
                if abs(self.current_y - next_aisle_y) < 0.15:  
                    self.turn_step = 2
                    self.turn_step_time = current_time
            elif self.turn_step == 2:
                msg.angular.z = 0.6 * direction
                if elapsed > 3.57:
                    self.turn_step = 3
            else:
                self.pass_count += 1
                self.state = 'DRIVING'
                self.plants_seen_this_pass = False
                self.pass_start_time = current_time
                self.last_plant_time = current_time
                
            self.publisher_cmd.publish(msg)
            self.draw_text(cv_image, f"ODOMETRY TURN: NAVIGATING TO Y={next_aisle_y:.2f}", (300, 100), cv2.FONT_HERSHEY_DUPLEX, 1.2, (255, 150, 0), 3)

        # STATE 3: DRIVING
        elif self.state == 'DRIVING':
            self.drive_forward()
            results = self.model(cv_image, verbose=False)
            
            in_cooldown = (current_time - self.last_spray_time) < self.cooldown_duration
            zone_color = (0, 255, 255) if in_cooldown else (0, 255, 0)
            
            cv2.rectangle(cv_image, (self.left_x1, self.tripwire_y1), (self.left_x2, self.tripwire_y2), zone_color, -1)
            cv2.rectangle(cv_image, (self.right_x1, self.tripwire_y1), (self.right_x2, self.tripwire_y2), zone_color, -1)
            
            target_y = 0.75 + ((self.pass_count - 1) * 3.0)
            
            # HUD Status Display
            self.draw_text(cv_image, f"TARGET Y: {target_y:.2f}m | CURRENT Y: {self.current_y:.2f}m", (350, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            self.draw_text(cv_image, f"PASS COUNT: {self.pass_count}", (350, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

            trigger_stop = False
            left_weed_present = False
            right_weed_present = False
            plant_seen_this_frame = False

            for r in results:
                boxes = r.boxes
                for box in boxes:
                    plant_seen_this_frame = True
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    class_id = int(box.cls[0])
                    
                    color = (255, 0, 0) if class_id == 0 else (0, 0, 255)
                    cv2.rectangle(cv_image, (x1, y1), (x2, y2), color, 2)
                    
                    label = "Crop" if class_id == 0 else "Weed"
                    # Add anti-aliased labels to the bounding boxes!
                    self.draw_text(cv_image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                    if class_id == 1: 
                        center_x = (x1 + x2) // 2
                        center_y = (y1 + y2) // 2
                        cv2.circle(cv_image, (center_x, center_y), 5, (0, 255, 255), -1)

                        if self.broad_y1 < center_y < self.broad_y2:
                            if self.left_x1 < center_x < self.left_x2:
                                left_weed_present = True
                            if self.right_x1 < center_x < self.right_x2:
                                right_weed_present = True

                        if self.tripwire_y1 < center_y < self.tripwire_y2:
                            if (self.left_x1 < center_x < self.left_x2) or (self.right_x1 < center_x < self.right_x2):
                                trigger_stop = True

            if plant_seen_this_frame:
                self.plants_seen_this_pass = True
                self.last_plant_time = current_time
            
            if self.plants_seen_this_pass and (current_time - self.last_plant_time > self.end_of_row_timeout):
                self.state = 'TURNING'
                self.turn_step = 0
                self.turn_step_time = current_time

            elif not self.plants_seen_this_pass and (current_time - self.pass_start_time > 10.0):
                self.state = 'FINISHED'

            if trigger_stop and not in_cooldown and self.state == 'DRIVING':
                self.stop_rover()
                self.state = 'SPRAYING'
                self.spray_start_time = current_time
                self.spray_left_active = left_weed_present
                self.spray_right_active = right_weed_present

        cv2.imshow("Spot-and-Treat HUD", cv_image)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = SpotAndTreat()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_rover()
        cv2.destroyAllWindows()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
