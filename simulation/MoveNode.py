#!/usr/bin/env python3
import math
import random
import rospy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


def euler_from_quaternion(x, y, z, w):
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


class PlatformController:
    def __init__(self):
        rospy.init_node('platform_controller', anonymous=True)

        # --- Маршрут (квадрат) ---
        default_waypoints = [
            6.5, 1.5, 
            8.5, 1.5, 
            8.5, 5.5, 
            6.5, 5.5, 
            6.5, 1.5
        ]
        wp_flat = rospy.get_param('~waypoints', default_waypoints)
        self.waypoints = [(wp_flat[i], wp_flat[i + 1]) for i in range(0, len(wp_flat), 2)]

        self.min_speed = 0.1
        self.max_speed = rospy.get_param('~max_speed', 0.3)
        self.change_interval = rospy.get_param('~speed_change_interval', 2.0)

        # --- Топики ---
        self.cmd_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)
        self.odom_sub = rospy.Subscriber('/odom', Odometry, self.odom_callback)

        # --- Состояние ---
        self.x = None
        self.y = None
        self.yaw = 0.0
        self.wp_idx = 0

        # Скорости
        self.target_speed = round(random.uniform(self.min_speed, self.max_speed), 2)
        self.current_speed = self.target_speed
        
        # Шаг изменения скорости за один цикл (при частоте 20 Гц и времени разгона ~0.25 с)
        # 0.2 / 0.25 с = 0.8 м/с^2 -> шаг за 0.05с равен 0.04 (но мы округлим до 0.01 для идеальной плавности)
        self.speed_step = 0.01 

        self.last_speed_change = rospy.Time.now()

        self.dt = 0.05
        self.rate = rospy.Rate(20)

    def odom_callback(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        self.yaw = euler_from_quaternion(q.x, q.y, q.z, q.w)

    def run(self):
        while not rospy.is_shutdown():
            if self.x is not None and self.waypoints:
                now = rospy.Time.now()

                # Целевая точка
                tx, ty = self.waypoints[self.wp_idx]
                dx = tx - self.x
                dy = ty - self.y
                distance = math.hypot(dx, dy)

                # Доехали до угла (< 0.1 м) -> переключаем точку
                if distance < 0.1:
                    self.wp_idx = (self.wp_idx + 1) % len(self.waypoints)
                    tx, ty = self.waypoints[self.wp_idx]
                    dx = tx - self.x
                    dy = ty - self.y

                # Считаем ошибку угла
                desired_yaw = math.atan2(dy, dx)
                yaw_error = math.atan2(math.sin(desired_yaw - self.yaw), math.cos(desired_yaw - self.yaw))

                # ПЕРЕКЛЮЧЕНИЕ РЕЖИМОВ (Прямая / Поворот)
                if abs(yaw_error) > 0.25:
                    # На повороте скорость строго фиксированная (0.1), без случайных скачков
                    desired_target_speed = self.min_speed
                    angular_z = max(-1.5, min(1.5, 3.0 * yaw_error))
                else:
                    # На прямой: меняем целевую скорость раз в N секунд с округлением до сотых (шаг 0.01)
                    if (now - self.last_speed_change).to_sec() >= self.change_interval:
                        self.last_speed_change = now
                        self.target_speed = round(random.uniform(self.min_speed, self.max_speed), 2)
                    
                    desired_target_speed = self.target_speed
                    angular_z = 1.0 * yaw_error

                # ПЛАВНЫЙ РАЗГОН/ТОРМОЖЕНИЕ (шаг 0.01 за итерацию)
                if abs(self.current_speed - desired_target_speed) <= self.speed_step:
                    self.current_speed = desired_target_speed
                elif self.current_speed < desired_target_speed:
                    self.current_speed = round(self.current_speed + self.speed_step, 2)
                else:
                    self.current_speed = round(self.current_speed - self.speed_step, 2)

                cmd = Twist()
                cmd.linear.x = float(self.current_speed)
                cmd.angular.z = float(angular_z)
                self.cmd_pub.publish(cmd)

            self.rate.sleep()


if __name__ == '__main__':
    try:
        controller = PlatformController()
        controller.run()
    except rospy.ROSInterruptException:
        pass